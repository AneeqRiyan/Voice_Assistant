#!/usr/bin/env python3
"""
Voice Assistant Setup Script
Sets up voice recognition and synthesis capabilities
"""

import os
import sys
import subprocess
import platform


def print_header(text):
    """Print a formatted header"""
    print("\n" + "="*70)
    print(f"  {text}")
    print("="*70)


def check_python_version():
    """Check Python version"""
    print_header("Checking Python Version")
    
    version = sys.version_info
    version_str = f"{version.major}.{version.minor}.{version.micro}"
    print(f"✓ Python {version_str}")
    
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print("❌ Python 3.8+ required")
        return False
    
    return True


def install_core_dependencies():
    """Install core dependencies"""
    print_header("Installing Core Dependencies")
    
    core_packages = [
        "requests>=2.28.0",
        "python-dateutil>=2.8.2",
        "pyttsx3>=2.90"
    ]
    
    print("Installing: " + ", ".join(core_packages))
    
    try:
        subprocess.check_call([
            sys.executable, "-m", "pip", "install", "-q"
        ] + core_packages)
        print("✓ Core dependencies installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install dependencies: {e}")
        return False


def install_vosk():
    """Install Vosk and dependencies for speech recognition"""
    print_header("Setting up Vosk (Offline Speech Recognition)")
    
    print("Vosk provides offline speech recognition.")
    print("Required packages: vosk, pocketsphinx, pyaudio")
    
    vosk_packages = [
        "vosk>=0.3.45",
        "pocketsphinx>=0.1.15",
    ]
    
    # Platform-specific pyaudio handling
    if sys.platform == "win32":
        print("\nWindows detected - installing PyAudio...")
        vosk_packages.append("pyaudio>=0.2.13")
    elif sys.platform == "linux":
        print("\nLinux detected - Please install PortAudio development files:")
        print("  sudo apt-get install portaudio19-dev")
        vosk_packages.append("pyaudio>=0.2.13")
    elif sys.platform == "darwin":
        print("\nmacOS detected - Please install PortAudio:")
        print("  brew install portaudio")
        vosk_packages.append("pyaudio>=0.2.13")
    
    try:
        subprocess.check_call([
            sys.executable, "-m", "pip", "install", "-q"
        ] + vosk_packages)
        print("✓ Vosk packages installed")
        return download_vosk_model()
    except subprocess.CalledProcessError as e:
        print(f"⚠️  Vosk installation encountered issues: {e}")
        print("   You can still use text input mode.")
        return False


def download_vosk_model():
    """Download and setup Vosk model"""
    print_header("Downloading Vosk Speech Model")
    
    model_dir = "data/vosk_model"
    
    if os.path.exists(model_dir):
        print(f"✓ Vosk model already exists at {model_dir}")
        return True
    
    print("\nTo download the Vosk model:")
    print("  1. Visit: https://alphacephei.com/vosk/models")
    print("  2. Download a model:")
    print("     - For English US: vosk-model-en-us-0.42 (~50MB)")
    print("     - For other languages: see the models page")
    print("  3. Extract the downloaded zip file")
    print("  4. Rename the folder to 'vosk_model'")
    print(f"  5. Move it to: {model_dir}")
    print("\nExample:")
    print("  unzip vosk-model-en-us-0.42.zip")
    print("  mkdir -p data/vosk_model")
    print(f"  mv vosk-model-en-us-0.42/* {model_dir}/")
    
    response = input("\nHave you downloaded and placed the model? (y/n): ").strip().lower()
    
    if response == 'y' and os.path.exists(model_dir):
        print("✓ Vosk model found!")
        return True
    else:
        print("⚠️  Vosk model not found. You can add it later.")
        print("    The system will fall back to alternative speech recognition.")
        return False


def install_speech_recognition():
    """Install speech_recognition library (for Windows/alternative backends)"""
    print_header("Installing SpeechRecognition Library")
    
    try:
        subprocess.check_call([
            sys.executable, "-m", "pip", "install", "-q",
            "SpeechRecognition>=3.8.1"
        ])
        print("✓ SpeechRecognition library installed")
        return True
    except subprocess.CalledProcessError:
        print("⚠️  SpeechRecognition installation failed (optional)")
        return False


def test_speech_components():
    """Test speech components"""
    print_header("Testing Speech Components")
    
    try:
        from speech.text_to_speech import TextToSpeech
        from speech.speech_to_text import SpeechToText
        
        # Test TTS
        print("\nTesting Text-to-Speech...")
        tts = TextToSpeech()
        print("✓ pyttsx3 working")
        
        # Test STT availability
        print("\nTesting Speech-to-Text...")
        stt = SpeechToText()
        backends = stt.get_available_backends()
        
        print(f"Available backends: {', '.join(backends)}")
        
        if stt.is_available():
            print("✓ Speech recognition available")
        else:
            print("⚠️  Speech recognition not fully configured")
            print("   Text input mode will be used as fallback")
        
        return True
    except Exception as e:
        print(f"⚠️  Error testing components: {e}")
        return False


def setup_voice():
    """Main voice setup function"""
    print("\n")
    print("╔" + "="*68 + "╗")
    print("║" + " "*68 + "║")
    print("║" + "  VOICE ASSISTANT - VOICE SETUP".center(68) + "║")
    print("║" + " "*68 + "║")
    print("╚" + "="*68 + "╝")
    
    # Check Python
    if not check_python_version():
        return False
    
    # Install core
    if not install_core_dependencies():
        return False
    
    # Choice for voice setup
    print_header("Voice Setup Options")
    print("\nChoose voice setup level:\n")
    print("  1. Basic (text input only)")
    print("  2. Vosk (offline speech recognition)")
    print("  3. Full (all available backends)")
    print("  4. Skip voice setup")
    
    choice = input("\nEnter your choice (1-4): ").strip()
    
    if choice == '1':
        print("✓ Core setup complete. Text input mode enabled.")
        return True
    
    elif choice == '2':
        install_vosk()
        
    elif choice == '3':
        install_vosk()
        install_speech_recognition()
    
    elif choice == '4':
        print("Skipping voice setup. You can enable it later.")
        return True
    
    else:
        print("Invalid choice. Skipping voice setup.")
        return True
    
    # Test components
    print_header("Testing Installation")
    
    try:
        from voice_assistant import VoiceAssistant
        assistant = VoiceAssistant(use_voice=True)
        print("✓ Voice Assistant initialized successfully!")
    except Exception as e:
        print(f"⚠️  Warning: {e}")
        print("   System will use text input as fallback")
    
    # Final summary
    print_header("Setup Complete!")
    print("\nYou can now run the voice assistant:")
    print("\n  Text mode:   python main.py --text")
    print("  Voice mode:  python main.py --voice")
    print("  Interactive: python main.py")
    print("  Demo:        python main.py --demo")
    
    return True


if __name__ == "__main__":
    success = setup_voice()
    sys.exit(0 if success else 1)
