"""
Main entry point for the Voice Assistant
"""

import sys
import argparse
from voice_assistant import VoiceAssistant


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(description='Voice Assistant for Weather and Calendar')
    parser.add_argument('--text', action='store_true', help='Use text input instead of voice')
    parser.add_argument('--voice', action='store_true', help='Use voice input/output')
    parser.add_argument('--demo', action='store_true', help='Run demo mode with sample queries')
    parser.add_argument('--history', action='store_true', help='Show conversation history')
    parser.add_argument('--clear-history', action='store_true', help='Clear conversation history')
    parser.add_argument('--setup-voice', action='store_true', help='Setup voice recognition')
    parser.add_argument('--setup-llm', action='store_true', help='Setup local LLM (Ollama)')
    parser.add_argument('--test-llm', action='store_true', help='Test LLM integration')
    
    args = parser.parse_args()
    
    # Handle voice setup
    if args.setup_voice:
        print("\nStarting voice setup wizard...")
        try:
            from setup_voice import setup_voice
            setup_voice()
        except Exception as e:
            print(f"Error running voice setup: {e}")
            print("\nYou can manually install voice packages:")
            print("  pip install vosk pocketsphinx pyaudio")
            print("  python setup_voice.py")
        return
    
    # Handle LLM setup
    if args.setup_llm:
        print("\nStarting LLM setup wizard...")
        try:
            from setup_llm import LLMSetupWizard
            wizard = LLMSetupWizard()
            wizard.run()
        except Exception as e:
            print(f"Error running LLM setup: {e}")
            print("\nYou can manually setup Ollama:")
            print("  1. Download from https://ollama.ai")
            print("  2. Run: ollama serve")
            print("  3. Download model: ollama pull mistral")
            print("  4. Run: python setup_llm.py")
        return
    
    # Handle LLM test
    if args.test_llm:
        print("\nTesting LLM integration...")
        try:
            from test_llm import test_llm_handler
            test_llm_handler()
        except Exception as e:
            print(f"Error testing LLM: {e}")
            print("\nMake sure Ollama is running:")
            print("  python setup_llm.py")
        return
    
    # Determine mode
    use_voice = not args.text  # Voice by default unless --text is specified
    if args.voice:
        use_voice = True
    
    # Initialize assistant
    assistant = VoiceAssistant(use_voice=use_voice)
    
    # Handle special commands
    if args.history:
        print("\n=== Conversation History ===")
        history = assistant.get_history()
        if not history:
            print("No conversation history.")
        for i, turn in enumerate(history, 1):
            print(f"\nTurn {i}:")
            print(f"  User: {turn['user']}")
            print(f"  Intent: {turn['intent']}")
            print(f"  Assistant: {turn['assistant']}")
        return
    
    if args.clear_history:
        assistant.clear_history()
        return
    
    if args.demo:
        print("\n=== Running Demo ===\n")
        demo_queries = [
            "What will the weather be like today in Marburg?",
            "What will the weather be on Friday in Frankfurt?",
            "Will it rain there on Saturday?",
            "Add an appointment titled Team Meeting for the 12th of January at 2pm",
            "What is my next appointment?",
            "Change the location to Room 5 for my appointment",
        ]
        
        for query in demo_queries:
            print(f"\nUser: {query}")
            assistant.process_input(query)
            print()
        return
    
    # Run interactive mode
    if use_voice:
        assistant.run_voice_mode()
    else:
        assistant.run_interactive()


if __name__ == "__main__":
    main()
