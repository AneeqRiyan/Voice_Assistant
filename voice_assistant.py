"""
Main voice assistant orchestrator
Coordinates all components of the voice assistant
"""

from nlu.intent_classifier import IntentClassifier
from nlu.entity_extractor import EntityExtractor
from llm.llm_handler import LLMHandler
from conversation.history import ConversationHistory, ContextManager
from conversation.response_generator import ResponseGenerator
from speech.text_to_speech import TextToSpeech
from speech.speech_to_text import SpeechToText
from config import SPEECH_RATE, SPEECH_VOLUME, USE_LLM, LLM_MODEL
from typing import Optional


class VoiceAssistant:
    """Main voice assistant controller"""
    
    def __init__(self, use_voice: bool = True, use_llm: bool = USE_LLM):
        """
        Initialize the voice assistant
        
        Args:
            use_voice: Whether to use voice input/output (vs text)
            use_llm: Whether to enable LLM for complex queries
        """
        self.use_voice = use_voice
        
        # Initialize components with LLM handler
        self.intent_classifier = LLMHandler(use_llm=use_llm, llm_model=LLM_MODEL)
        self.entity_extractor = EntityExtractor()
        self.response_generator = ResponseGenerator()
        
        # Initialize conversation management
        self.history = ConversationHistory()
        self.context_manager = ContextManager()
        
        # Initialize speech components
        if use_voice:
            self.tts = TextToSpeech(rate=SPEECH_RATE, volume=SPEECH_VOLUME)
            self.stt = SpeechToText()
        else:
            self.tts = None
            self.stt = None
    
    def process_input(self, user_input: Optional[str] = None) -> str:
        """
        Process user input and generate response
        
        Args:
            user_input: Text input (if None and use_voice=True, will listen for speech)
            
        Returns:
            Assistant's response
        """
        # Get user input
        if user_input is None:
            if self.use_voice and self.stt:
                print("\n" + "="*60)
                user_input = self.stt.listen()
                if not user_input:
                    response = "I didn't hear anything. Please try again."
                    self._output_response(response)
                    return response
            else:
                print("\n" + "="*60)
                user_input = input("You: ").strip()
                if not user_input:
                    return ""
        
        print(f"You: {user_input}")
        
        # Classify intent
        intent, confidence = self.intent_classifier.classify(user_input)
        print(f"[Intent: {intent} (confidence: {confidence:.2f})]")
        
        # Extract entities
        entities = self.entity_extractor.extract_all_entities(user_input, self.context_manager.get_full_context())
        
        # Update context
        if entities.get('location'):
            self.context_manager.set_location(entities['location'])
        if entities.get('date_ref'):
            self.context_manager.set_date(entities['date_ref'])
        
        # Generate response based on intent
        response = self._generate_response(intent, user_input, entities)
        
        # Store in history
        self.history.add_turn(user_input, response, intent, entities)
        
        # Output response
        print(f"Assistant: {response}")
        self._output_response(response)
        
        return response
    
    def _generate_response(self, intent: str, user_input: str, entities: dict) -> str:
        """Generate response based on intent"""
        context = self.context_manager.get_full_context()
        
        if intent == "WEATHER_QUERY":
            return self.response_generator.handle_weather_query(user_input, context)
        elif intent == "CALENDAR_CREATE":
            response = self.response_generator.handle_calendar_create(user_input, context)
            # Extract and store created event ID if successful
            if "created" in response.lower() and entities.get('appointment_details', {}).get('title'):
                # Try to get the ID from recent API calls
                events = self.response_generator.calendar_client.get_all_events()
                if events:
                    # Assume the last created event is at the end
                    last_event = events[-1] if isinstance(events, list) else events
                    event_id = last_event.get('id') or last_event.get('event_id')
                    if event_id:
                        self.context_manager.set_created_event(event_id, entities.get('appointment_details', {}).get('title', ''))
            return response
        elif intent == "CALENDAR_LIST":
            return self.response_generator.handle_calendar_list(user_input, context)
        elif intent == "CALENDAR_DELETE":
            return self.response_generator.handle_calendar_delete(user_input, context)
        elif intent == "CALENDAR_UPDATE":
            return self.response_generator.handle_calendar_update(user_input, context)
        else:
            return self.response_generator.handle_unknown(user_input)
    
    def _output_response(self, response: str):
        """Output response via voice or text"""
        if self.use_voice and self.tts:
            try:
                self.tts.speak(response)
            except Exception as e:
                print(f"TTS error: {e}")
    
    def run_interactive(self):
        """Run in interactive mode"""
        print("\n" + "="*60)
        print("Voice Assistant Started")
        print("="*60)
        print("Commands:")
        print("  - Ask about weather: 'What will the weather be like today in Marburg?'")
        print("  - Manage calendar: 'Add an appointment...', 'What's my next appointment?'")
        print("  - Type 'exit' to quit")
        print("="*60)
        
        while True:
            try:
                self.process_input()
            except KeyboardInterrupt:
                print("\n\nGoodbye!")
                break
            except Exception as e:
                print(f"Error: {e}")
                continue
    
    def run_voice_mode(self):
        """Run in voice-input mode"""
        print("\n" + "="*60)
        print("🎤 Voice Assistant Started (Voice Mode)")
        print("="*60)
        
        if self.stt:
            backends = self.stt.get_available_backends()
            print(f"Available speech recognition backends:")
            for backend in backends:
                print(f"  ✓ {backend}")
        
        print("\nListening for voice commands...")
        print("Say 'exit' or 'quit' to stop")
        print("="*60)
        
        while True:
            try:
                print("\n🎤 Ready for next command...")
                user_input = self.stt.listen() if self.stt else None
                
                if not user_input:
                    print("No input detected. Try again.")
                    continue
                
                if user_input.lower() in ['exit', 'quit', 'bye', 'goodbye']:
                    print("Goodbye!")
                    self._output_response("Goodbye!")
                    break
                
                self.process_input(user_input)
                
            except KeyboardInterrupt:
                print("\n\nGoodbye!")
                break
            except Exception as e:
                print(f"Error: {e}")
                continue
    
    def get_history(self):
        """Get conversation history"""
        return self.history.get_full_history()
    
    def clear_history(self):
        """Clear conversation history"""
        self.history.clear_history()
        self.context_manager.clear_context()
        print("Conversation history cleared.")
