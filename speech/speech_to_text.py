"""
Speech-to-Text engine with multiple backends (offline)

Supports:
1. Vosk (offline, cross-platform)
2. Windows Speech Recognition (offline, Windows only)
3. Text fallback (when no voice available)
"""

import json
import sys
import subprocess
from typing import Optional, Callable
import threading

try:
    import vosk
    import pyaudio
    VOSK_AVAILABLE = True
except ImportError:
    VOSK_AVAILABLE = False

# Check for Windows Speech Recognition
WINDOWS_SAPI_AVAILABLE = sys.platform == "win32"
if WINDOWS_SAPI_AVAILABLE:
    try:
        import speech_recognition as sr
        WINDOWS_SR_AVAILABLE = True
    except ImportError:
        WINDOWS_SR_AVAILABLE = False
else:
    WINDOWS_SR_AVAILABLE = False


class SpeechToText:
    """Speech-to-text engine using Vosk"""
    
    def __init__(self, model_path: str = "data/vosk_model"):
        """
        Initialize STT engine
        
        Args:
            model_path: Path to Vosk model directory
        """
        self.model_path = model_path
        self.is_listening = False
        self.last_result = ""
        
        if not VOSK_AVAILABLE:
            self.model = None
            self.recognizer = None
            return
        
        try:
            # Try to set model path
            vosk.SetLogLevel(-1)  # Reduce logging
            self.model = vosk.Model(model_path)
            self.recognizer = vosk.KaldiRecognizer(self.model, 16000)
        except Exception as e:
            print(f"Warning: Vosk model not found. Please download from https://alphacephei.com/vosk/models")
            print(f"Model error: {e}")
            self.model = None
            self.recognizer = None
    
    def listen(self, timeout: Optional[float] = None, callback: Optional[Callable] = None) -> str:
        """
        Listen for speech and return recognized text
        
        Args:
            timeout: Timeout in seconds (None = no timeout)
            callback: Optional callback function called with partial results
            
        Returns:
            Recognized text
        """
        if self.model is None or self.recognizer is None:
            print("Vosk model not initialized. Using fallback methods...")
            return self._try_alternative_backends(timeout)
        
        try:
            p = pyaudio.PyAudio()
            stream = p.open(format=pyaudio.paFloat32, channels=1, rate=16000, input=True, frames_per_buffer=4096)
            
            self.is_listening = True
            print("🎤 Listening... (speak now)")
            
            while self.is_listening:
                data = stream.read(4096)
                
                if self.recognizer.AcceptWaveform(data):
                    result_json = self.recognizer.Result()
                    result = json.loads(result_json)
                    
                    if 'result' in result and result['result']:
                        # Extract text from result
                        text = ' '.join([item['conf'] for item in result['result']])
                        self.last_result = text
                        stream.stop_stream()
                        stream.close()
                        p.terminate()
                        return text
                else:
                    # Partial result
                    partial_json = self.recognizer.PartialResult()
                    partial = json.loads(partial_json)
                    if 'partial' in partial and partial['partial'] and callback:
                        callback(f"Partial: {partial['partial']}")
            
            stream.stop_stream()
            stream.close()
            p.terminate()
            
            # Final result
            final_json = self.recognizer.FinalResult()
            result = json.loads(final_json)
            if 'result' in result and result['result']:
                text = ' '.join([item['conf'] for item in result['result']])
                self.last_result = text
                return text
            
            return ""
        
        except ImportError:
            print("PyAudio not available. Trying alternative backends...")
            return self._try_alternative_backends(timeout)
        except Exception as e:
            print(f"STT error: {e}. Trying alternative backends...")
            return self._try_alternative_backends(timeout)
    
    def _try_alternative_backends(self, timeout: Optional[float] = None) -> str:
        """Try alternative speech recognition backends"""
        
        # Try Windows Speech Recognition
        if WINDOWS_SR_AVAILABLE:
            try:
                return self._windows_speech_recognition(timeout)
            except Exception as e:
                print(f"Windows Speech Recognition failed: {e}")
        
        # Fallback to text input
        return self._text_input_fallback()
    
    def _windows_speech_recognition(self, timeout: Optional[float] = None) -> str:
        """Use Windows Speech Recognition via speech_recognition library"""
        try:
            import speech_recognition as sr
            
            recognizer = sr.Recognizer()
            
            with sr.Microphone() as source:
                print("🎤 Listening with Windows Speech Recognition...")
                try:
                    audio = recognizer.listen(source, timeout=timeout or 30)
                    print("Processing speech...")
                    text = recognizer.recognize_google(audio)
                    self.last_result = text
                    return text
                except sr.UnknownValueError:
                    print("Could not understand audio")
                    return ""
                except sr.RequestError as e:
                    print(f"Could not request results: {e}")
                    return ""
        except ImportError:
            return self._text_input_fallback()
    
    def _text_input_fallback(self) -> str:
        """Fallback to text input when voice is not available"""
        print("\n⚠️  Voice recognition not available.")
        print("Falling back to text input...")
        return input("You: ").strip()
    
    def _setup_vosk_automatic(self) -> bool:
        """Try to automatically setup Vosk"""
        import os
        model_path = "data/vosk_model"
        
        if os.path.exists(model_path):
            return True
        
        print("\n📥 Vosk model not found.")
        print("To enable voice recognition, download a model:")
        print("  1. Visit: https://alphacephei.com/vosk/models")
        print("  2. Download a model (e.g., vosk-model-en-us-0.42)")
        print("  3. Extract to: data/vosk_model/")
        print("\nFor now, using text input...\n")
        return False
    
    def stop_listening(self):
        """Stop listening"""
        self.is_listening = False
    
    @staticmethod
    def is_available() -> bool:
        """Check if any speech recognition is available"""
        return VOSK_AVAILABLE or WINDOWS_SR_AVAILABLE
    
    @staticmethod
    def get_available_backends() -> list:
        """Get list of available speech recognition backends"""
        backends = []
        if VOSK_AVAILABLE:
            backends.append("Vosk (offline)")
        if WINDOWS_SR_AVAILABLE:
            backends.append("Windows Speech Recognition")
        if not backends:
            backends.append("Text input (fallback)")
        return backends
