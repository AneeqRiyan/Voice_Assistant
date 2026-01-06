"""
Test script for the voice assistant
"""

from voice_assistant import VoiceAssistant

def test_weather_queries():
    """Test weather-related queries"""
    print("\n=== TESTING WEATHER QUERIES ===\n")
    assistant = VoiceAssistant(use_voice=False)
    
    queries = [
        "What will the weather be like today in Marburg?",
        "What will the weather be on Friday in Frankfurt?",
        "Will it rain there on Saturday?",
        "Weather today in Berlin?",
    ]
    
    for query in queries:
        assistant.process_input(query)
        print()


def test_calendar_queries():
    """Test calendar-related queries"""
    print("\n=== TESTING CALENDAR QUERIES ===\n")
    assistant = VoiceAssistant(use_voice=False)
    
    queries = [
        "Add an appointment titled Team Meeting for the 12th of January at 2pm",
        "Where is my next appointment?",
        "What appointments do I have?",
    ]
    
    for query in queries:
        assistant.process_input(query)
        print()


def test_context_references():
    """Test context references from previous turns"""
    print("\n=== TESTING CONTEXT REFERENCES ===\n")
    assistant = VoiceAssistant(use_voice=False)
    
    # First create an appointment
    assistant.process_input("Add an appointment titled Project Review for tomorrow at 3pm in Room 12")
    print()
    
    # Then reference it
    assistant.process_input("Delete the previously created appointment")
    print()
    
    # Check next appointment
    assistant.process_input("What's my next appointment?")
    print()


if __name__ == "__main__":
    test_weather_queries()
    test_calendar_queries()
    test_context_references()
    
    print("\n=== ALL TESTS COMPLETED ===\n")
