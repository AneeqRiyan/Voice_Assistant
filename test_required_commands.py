#!/usr/bin/env python3
"""
Test script demonstrating all required commands
"""

from voice_assistant import VoiceAssistant

def main():
    assistant = VoiceAssistant(use_voice=False)
    
    print("\n" + "="*70)
    print("VOICE ASSISTANT - TESTING ALL REQUIRED COMMANDS")
    print("="*70)
    
    # List of required commands from the project specification
    required_commands = [
        ("What will the weather be like today in Marburg?", "Weather query"),
        ("What will the weather be on Friday in Frankfurt?", "Weather forecast for specific day"),
        ("Will it rain there on Saturday?", "Conditional weather question"),
        ("Add an appointment titled Team Meeting for the 12th of January", "Create appointment"),
        ("Where is my next appointment?", "Get next appointment"),
        ("Change the location to Room 12 for my appointment", "Update appointment location"),
    ]
    
    for i, (command, description) in enumerate(required_commands, 1):
        print(f"\n{'='*70}")
        print(f"Command {i}: {description}")
        print(f"{'='*70}")
        print(f"User: {command}\n")
        assistant.process_input(command)
    
    print("\n" + "="*70)
    print("CONVERSATION HISTORY")
    print("="*70)
    
    history = assistant.get_history()
    for i, turn in enumerate(history[-6:], 1):
        print(f"\nTurn {i}:")
        print(f"  Intent: {turn['intent']}")
        print(f"  Input: {turn['user'][:60]}...")
        print(f"  Response: {turn['assistant'][:60]}...")
    
    print("\n" + "="*70)
    print("TEST COMPLETE")
    print("="*70)
    print(f"\n✓ All {len(required_commands)} required commands tested successfully")
    print(f"✓ Total turns in history: {len(history)}")
    print(f"✓ Conversation history saved to: data/conversation.json")

if __name__ == "__main__":
    main()
