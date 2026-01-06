#!/usr/bin/env python3
"""
Test script for LLM integration
Shows hybrid routing and LLM capabilities
"""

import sys
from llm.llm_handler import LLMHandler


def test_llm_handler():
    """Test LLM handler with various queries"""
    
    print("\n" + "=" * 70)
    print("🤖 LLM Handler Test")
    print("=" * 70)
    
    # Initialize handler
    print("\n📍 Initializing LLM Handler...")
    handler = LLMHandler(use_llm=True, llm_model="mistral")
    
    # Show status
    status = handler.get_status()
    print("\n📊 Handler Status:")
    print(f"  LLM Available: {'✓' if status['llm_available'] else '✗'}")
    print(f"  Model: {status['llm_model']}")
    print(f"  Pattern Threshold: {status['pattern_threshold']:.1%}")
    print(f"  Complexity Words: {status['complexity_threshold']}")
    print(f"  Cache Size: {status['llm_cache_size']}")
    
    if not status['llm_available']:
        print("\n⚠ LLM not available. Using patterns only.")
        print("To enable LLM:")
        print("  1. Install Ollama: https://ollama.ai")
        print("  2. Run: ollama serve")
        print("  3. Download model: ollama pull mistral")
        print("  4. Run this test again\n")
    
    # Test cases
    test_cases = [
        ("What's the weather in Berlin?", "Simple - clear intent"),
        ("Weather?", "Very simple - minimal words"),
        ("I need to schedule something on Friday afternoon around 2pm", "Complex - long, natural language"),
        ("Can you tell me what appointments I have next week?", "Complex - question format"),
        ("Create appointment", "Simple - clear action"),
        ("Add a meeting", "Simple - clear action"),
        ("I'd like to know about weather in multiple cities", "Moderate - multiple conditions"),
    ]
    
    print("\n" + "=" * 70)
    print("🧪 Testing Intent Classification")
    print("=" * 70)
    
    for i, (text, description) in enumerate(test_cases, 1):
        print(f"\n{i}. {description}")
        print(f"   Query: \"{text}\"")
        
        # Check if complex
        is_complex = handler.is_complex_query(text)
        print(f"   Complex: {'Yes' if is_complex else 'No'}")
        
        # Classify intent
        intent, confidence = handler.classify(text)
        print(f"   Intent: {intent} (confidence: {confidence:.1%})")
        
        # Show all scores
        scores = handler.get_all_scores(text)
        top_3 = sorted(scores.items(), key=lambda x: x[1], reverse=True)[:3]
        print(f"   Top intents: {', '.join(f'{i[0]}({i[1]:.0%})' for i in top_3)}")
    
    # Show routing logic
    print("\n" + "=" * 70)
    print("🔄 Routing Logic")
    print("=" * 70)
    print("""
    The hybrid system uses this routing:
    
    1. Pattern Match (FAST, <100ms)
       └─ If confidence >= 70% → Return (simple query)
       └─ If confidence < 70% → Go to step 2
    
    2. Check Complexity (>15 words or multiple conditions)
       └─ If simple → Return pattern result
       └─ If complex → Go to step 3
    
    3. Try LLM (ACCURATE, 3-5s)
       └─ If LLM available → Use LLM result
       └─ If LLM unavailable → Use pattern result
    
    Result: Fast for simple queries, accurate for complex ones
    """)
    
    # LLM-specific tests
    if status['llm_available']:
        print("\n" + "=" * 70)
        print("🧠 LLM-Specific Tests")
        print("=" * 70)
        
        print("\n1️⃣ Entity Extraction Test")
        query = "Schedule a meeting with John on Friday at 2pm in Room 5"
        print(f"   Query: \"{query}\"")
        entities = handler.llm_extract_entities(query)
        if entities:
            print(f"   Extracted: {entities}")
        else:
            print("   ⚠ Could not extract (LLM unavailable)")
        
        print("\n2️⃣ Response Generation Test")
        context = "User asked about weather in Berlin"
        response = handler.llm_generate_response("WEATHER_QUERY", context)
        if response:
            print(f"   Context: {context}")
            print(f"   Generated: {response}")
        else:
            print("   ⚠ Could not generate (LLM unavailable)")
    
    # Summary
    print("\n" + "=" * 70)
    print("✅ Test Complete")
    print("=" * 70)
    print("\nNext steps:")
    if not status['llm_available']:
        print("  1. Setup Ollama: python setup_llm.py")
        print("  2. Run main system: python main.py --text")
    else:
        print("  1. Try complex queries: python main.py --text")
        print("  2. Enable voice: python setup_voice.py")
        print("  3. Use voice mode: python main.py --voice")
    print()


if __name__ == "__main__":
    try:
        test_llm_handler()
    except KeyboardInterrupt:
        print("\n\n⚠ Test interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
