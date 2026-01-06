"""
Conversation history and context management
"""

import json
import os
from datetime import datetime
from typing import List, Dict, Optional


def _convert_to_serializable(obj):
    """Recursively convert objects to JSON-serializable format"""
    if isinstance(obj, datetime):
        return obj.isoformat()
    elif isinstance(obj, dict):
        return {k: _convert_to_serializable(v) for k, v in obj.items()}
    elif isinstance(obj, (list, tuple)):
        return [_convert_to_serializable(item) for item in obj]
    else:
        return obj


class ConversationHistory:
    """Manage conversation history"""
    
    def __init__(self, history_file: str = "data/conversation.json"):
        self.history_file = history_file
        self.history: List[Dict] = []
        self.load_history()
    
    def add_turn(self, user_input: str, assistant_output: str, intent: str = "", context: Dict = None):
        """
        Add a conversation turn
        
        Args:
            user_input: User's spoken input
            assistant_output: Assistant's response
            intent: Detected intent
            context: Additional context data
        """
        turn = {
            'timestamp': datetime.now().isoformat(),
            'user': user_input,
            'assistant': assistant_output,
            'intent': intent,
            'context': _convert_to_serializable(context or {})
        }
        self.history.append(turn)
        self.save_history()
    
    def get_last_turn(self) -> Optional[Dict]:
        """Get the last conversation turn"""
        if self.history:
            return self.history[-1]
        return None
    
    def get_last_n_turns(self, n: int) -> List[Dict]:
        """Get the last n conversation turns"""
        return self.history[-n:] if self.history else []
    
    def get_full_history(self) -> List[Dict]:
        """Get full conversation history"""
        return self.history.copy()
    
    def load_history(self):
        """Load history from file"""
        if os.path.exists(self.history_file):
            try:
                with open(self.history_file, 'r') as f:
                    self.history = json.load(f)
            except:
                self.history = []
        else:
            self.history = []
    
    def save_history(self):
        """Save history to file"""
        os.makedirs(os.path.dirname(self.history_file) or '.', exist_ok=True)
        try:
            with open(self.history_file, 'w') as f:
                json.dump(self.history, f, indent=2)
        except Exception as e:
            print(f"Error saving history: {e}")
    
    def clear_history(self):
        """Clear conversation history"""
        self.history = []
        self.save_history()
    
    def search_history(self, keyword: str) -> List[Dict]:
        """Search history for keyword"""
        return [turn for turn in self.history if keyword.lower() in turn['user'].lower() or 
                keyword.lower() in turn['assistant'].lower()]


class ContextManager:
    """Manage conversation context and references"""
    
    def __init__(self, context_file: str = "data/context.json"):
        self.context_file = context_file
        self.context: Dict = {
            'last_location': None,
            'last_date': None,
            'last_created_event_id': None,
            'last_created_event_title': None,
            'last_event_ids': [],  # List of recently accessed event IDs
        }
        self.load_context()
    
    def set_location(self, location: str):
        """Set last mentioned location"""
        if location:
            self.context['last_location'] = location
            self.save_context()
    
    def get_location(self) -> Optional[str]:
        """Get last mentioned location"""
        return self.context.get('last_location')
    
    def set_date(self, date_str: str):
        """Set last mentioned date"""
        if date_str:
            self.context['last_date'] = date_str
            self.save_context()
    
    def get_date(self) -> Optional[str]:
        """Get last mentioned date"""
        return self.context.get('last_date')
    
    def set_created_event(self, event_id: int, event_title: str):
        """Track a newly created event"""
        self.context['last_created_event_id'] = event_id
        self.context['last_created_event_title'] = event_title
        if event_id not in self.context['last_event_ids']:
            self.context['last_event_ids'].append(event_id)
        # Keep only last 5 event IDs
        self.context['last_event_ids'] = self.context['last_event_ids'][-5:]
        self.save_context()
    
    def get_last_created_event_id(self) -> Optional[int]:
        """Get the ID of the last created event"""
        return self.context.get('last_created_event_id')
    
    def get_full_context(self) -> Dict:
        """Get full context"""
        return self.context.copy()
    
    def load_context(self):
        """Load context from file"""
        if os.path.exists(self.context_file):
            try:
                with open(self.context_file, 'r') as f:
                    saved_context = json.load(f)
                    self.context.update(saved_context)
            except:
                pass
    
    def save_context(self):
        """Save context to file"""
        os.makedirs(os.path.dirname(self.context_file) or '.', exist_ok=True)
        try:
            with open(self.context_file, 'w') as f:
                json.dump(self.context, f, indent=2)
        except Exception as e:
            print(f"Error saving context: {e}")
    
    def clear_context(self):
        """Clear context"""
        self.context = {
            'last_location': None,
            'last_date': None,
            'last_created_event_id': None,
            'last_created_event_title': None,
            'last_event_ids': [],
        }
        self.save_context()
