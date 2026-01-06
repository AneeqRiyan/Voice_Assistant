"""
Text-to-Speech engine using pyttsx3 (fully offline)
"""

import pyttsx3
from typing import Optional
import threading


class TextToSpeech:
    """Text-to-speech engine using pyttsx3"""
    
    def __init__(self, rate: int = 150, volume: float = 1.0):
        """
        Initialize TTS engine
        
        Args:
            rate: Speech rate in words per minute
            volume: Volume (0.0 to 1.0)
        """
        self.engine = pyttsx3.init()
        self.engine.setProperty('rate', rate)
        self.engine.setProperty('volume', volume)
        self.is_speaking = False
    
    def speak(self, text: str, wait: bool = True):
        """
        Speak the given text
        
        Args:
            text: Text to speak
            wait: Wait for speech to finish before returning
        """
        if not text:
            return
        
        self.is_speaking = True
        try:
            self.engine.say(text)
            if wait:
                self.engine.runAndWait()
            self.is_speaking = False
        except Exception as e:
            print(f"TTS error: {e}")
            self.is_speaking = False
    
    def speak_async(self, text: str):
        """Speak text asynchronously"""
        thread = threading.Thread(target=self.speak, args=(text, True))
        thread.daemon = True
        thread.start()
    
    def stop(self):
        """Stop current speech"""
        try:
            self.engine.stop()
            self.is_speaking = False
        except:
            pass
    
    def set_rate(self, rate: int):
        """Set speech rate"""
        self.engine.setProperty('rate', rate)
    
    def set_volume(self, volume: float):
        """Set volume (0.0 to 1.0)"""
        volume = max(0.0, min(1.0, volume))
        self.engine.setProperty('volume', volume)
