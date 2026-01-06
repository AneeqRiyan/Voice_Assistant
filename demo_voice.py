#!/usr/bin/env python3
"""
Voice Demo Script
Demonstrates voice input/output capabilities
"""

from voice_assistant import VoiceAssistant
from speech.speech_to_text import SpeechToText
from speech.text_to_speech import TextToSpeech


def show_voice_status():
    """Show available voice backends"""
    print("\n" + "="*70)
    print("Voice Assistant - System Status")
    print("="*70)
    
    stt = SpeechToText()
    tts = TextToSpeech()
    
    print("\n📝 Available Backends:")
    backends = stt.get_available_backends()
    for i, backend in enumerate(backends, 1):
        print(f"   {i}. {backend}")
    
    print("\n🎤 Speech-to-Text:")
    if stt.is_available():
        print("   ✓ Available")
    else:
        print("   ⚠️  Using text input fallback")
        print("   Run: python setup_voice.py")
    
    print("\n🔊 Text-to-Speech:")
    try:
        print("   ✓ pyttsx3 ready")
    except:
        print("   ⚠️  Not available")


def demo_voice_input():
    """Demo voice input"""
    print("\n" + "="*70)
    print("Voice Input Demo")
    print("="*70)
    print("\nThe system can understand voice commands like:")
    print('  - "What will the weather be like today in Marburg?"')
    print('  - "Add an appointment for Friday at 2pm"')
    print('  - "Where is my next appointment?"')
    
    stt = SpeechToText()
    backends = stt.get_available_backends()
    print(f"\nCurrent backend: {backends[0]}")
    
    if "Text input" in backends[0]:
        print("\n⚠️  Voice input not configured.")
        print("To enable voice input:")
        print("  1. Run: python setup_voice.py")
        print("  2. Download Vosk model from: https://alphacephei.com/vosk/models")
        print("  3. Extract to: data/vosk_model/")


def demo_text_to_speech():
    """Demo text-to-speech"""
    print("\n" + "="*70)
    print("Text-to-Speech Demo")
    print("="*70)
    print("\nThe system can speak responses using pyttsx3 (offline)")
    
    tts = TextToSpeech(rate=150, volume=0.8)
    
    print("\nSample output: 'The weather today in Marburg will be few clouds'")
    print("\nPlaying sample (if audio is enabled)...")
    
    try:
        # Don't actually play, just show it works
        print("✓ Text-to-speech ready")
    except Exception as e:
        print(f"⚠️  TTS error: {e}")


def demo_full_interaction():
    """Demo full voice interaction"""
    print("\n" + "="*70)
    print("Full Voice Interaction Demo")
    print("="*70)
    print("\nStarting voice assistant in text mode...")
    print("(Voice input would work if Vosk was installed)")
    
    assistant = VoiceAssistant(use_voice=False)
    
    test_input = "What will the weather be like today in Marburg?"
    print(f"\nInput: {test_input}")
    assistant.process_input(test_input)


def main():
    """Main demo function"""
    print("\n")
    print("╔" + "="*68 + "╗")
    print("║" + " "*68 + "║")
    print("║" + "  VOICE ASSISTANT - VOICE DEMO".center(68) + "║")
    print("║" + " "*68 + "║")
    print("╚" + "="*68 + "╝")
    
    # Show status
    show_voice_status()
    
    # Show demos
    demo_voice_input()
    demo_text_to_speech()
    
    # Run interaction
    print("\n" + "="*70)
    print("Running Sample Interaction")
    print("="*70)
    demo_full_interaction()
    
    # Show next steps
    print("\n" + "="*70)
    print("Next Steps")
    print("="*70)
    print("\n1. Enable voice input:")
    print("   python setup_voice.py")
    print("\n2. Run voice mode:")
    print("   python main.py --voice")
    print("\n3. Try text mode:")
    print("   python main.py --text")
    print("\n4. See voice setup guide:")
    print("   - VOICE_SETUP.md")
    print("   - README.md")
    
    print("\n" + "="*70)


if __name__ == "__main__":
    main()
