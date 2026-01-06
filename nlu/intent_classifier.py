"""
Intent classification engine
"""

import re
from typing import Tuple, Dict
from config import INTENT_PATTERNS


class IntentClassifier:
    """Classify user intents from natural language input"""
    
    def __init__(self):
        self.patterns = INTENT_PATTERNS
    
    def classify(self, text: str) -> Tuple[str, float]:
        """
        Classify the intent of a text
        
        Args:
            text: User input text
            
        Returns:
            Tuple of (intent, confidence) where confidence is 0-1
        """
        text_lower = text.lower().strip()
        scores = {}
        
        for intent, pattern_list in self.patterns.items():
            matches = 0
            for pattern in pattern_list:
                if re.search(pattern, text_lower):
                    matches += 1
            
            if matches > 0:
                # Confidence based on number of matches
                scores[intent] = min(1.0, matches / len(pattern_list))
        
        if not scores:
            return "UNKNOWN", 0.0
        
        # Get intent with highest score
        best_intent = max(scores, key=scores.get)
        return best_intent, scores[best_intent]
    
    def get_all_scores(self, text: str) -> Dict[str, float]:
        """Get confidence scores for all intents"""
        text_lower = text.lower().strip()
        scores = {}
        
        for intent, pattern_list in self.patterns.items():
            matches = 0
            for pattern in pattern_list:
                if re.search(pattern, text_lower):
                    matches += 1
            
            if matches > 0:
                scores[intent] = min(1.0, matches / len(pattern_list))
        
        return scores
