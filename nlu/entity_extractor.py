"""
Entity extraction from user input
"""

import re
from typing import Dict, List, Optional
from utils.validators import Validator
from utils.date_parser import DateParser
from datetime import datetime


class EntityExtractor:
    """Extract entities from user input"""
    
    def extract_location(self, text: str) -> Optional[str]:
        """
        Extract location from text
        
        Examples:
            "What will the weather be in Marburg?" -> "Marburg"
            "Weather in Frankfurt?" -> "Frankfurt"
        """
        # Patterns: "in/at/around LOCATION"
        patterns = [
            r'(?:in|at|around)\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)',
            r'(?:in|at|around)\s+(\w+)',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                location = match.group(1).strip()
                if Validator.is_valid_location(location):
                    return location
        
        return None
    
    def extract_appointment_details(self, text: str) -> Dict:
        """
        Extract appointment details from text
        
        Returns dict with: title, date, time, location, description
        """
        details = {}
        
        # Extract title (pattern: "titled/called/named XYZ")
        title_match = re.search(r'(?:titled|called|named)\s+([^,\\.?!]+)', text)
        if title_match:
            details['title'] = title_match.group(1).strip()
        else:
            # Try to extract from beginning or after "appointment"
            appt_match = re.search(r'(?:appointment|event|meeting)\s+(?:titled|called|named|for|"\s*)([^,\\.?!]+)', text)
            if appt_match:
                details['title'] = appt_match.group(1).strip()
        
        # Extract date (pattern: "for DATE", "on DATE", "the DATE")
        date_patterns = [
            r'(?:for|on|the)\s+(\d{1,2})?(?:st|nd|rd|th)?\s+(?:of\s+)?(\w+)',  # "12th of January"
            r'(?:for|on|the)\s+(\w+)',  # "on Friday", "for tomorrow"
        ]
        
        for pattern in date_patterns:
            match = re.search(pattern, text)
            if match:
                date_str = ' '.join([g for g in match.groups() if g])
                try:
                    details['date'] = DateParser.parse_date(date_str)
                except:
                    pass
                break
        
        # Extract time (pattern: "at TIME")
        time_match = re.search(r'at\s+(\d{1,2}):(\d{2})(?:\s*(?:am|pm))?', text)
        if time_match:
            details['time'] = f"{time_match.group(1)}:{time_match.group(2)}"
        
        # Extract location (pattern: "at LOCATION", "in LOCATION")
        location_match = re.search(r'(?:at|in)\s+(?:the\s+)?([A-Za-z\s]+?)(?:\s*(?:,|\.|\?|$))', text)
        if location_match:
            location = location_match.group(1).strip()
            if Validator.is_valid_location(location):
                details['location'] = location
        
        return details
    
    def extract_date_reference(self, text: str) -> Optional[str]:
        """
        Extract date reference from text
        
        Examples:
            "What will the weather be on Friday?" -> "Friday"
            "Weather today?" -> "today"
        """
        date_keywords = ['today', 'tomorrow', 'yesterday', 'monday', 'tuesday', 'wednesday',
                        'thursday', 'friday', 'saturday', 'sunday']
        
        text_lower = text.lower()
        for keyword in date_keywords:
            if keyword in text_lower:
                return keyword
        
        # Try to match date patterns like "12th of January"
        match = re.search(r'(\d{1,2})(?:st|nd|rd|th)?\s+(?:of\s+)?(\w+)', text)
        if match:
            return ' '.join([match.group(1), match.group(2)])
        
        return None
    
    def extract_event_id(self, text: str, context: Dict = None) -> Optional[int]:
        """
        Extract event ID from text or use context
        
        Examples:
            "Delete appointment 5" -> 5
            "Delete the previously created appointment" -> extract from context
        """
        # Direct ID extraction: "appointment 5", "event 3"
        match = re.search(r'(?:appointment|event|meeting)\s+(\d+)', text)
        if match:
            return int(match.group(1))
        
        # Check for context references
        if context and 'last_created_event_id' in context:
            if any(word in text.lower() for word in ['previously', 'that one', 'last', 'recent', 'earlier']):
                return context['last_created_event_id']
        
        return None
    
    def extract_all_entities(self, text: str, context: Dict = None) -> Dict:
        """Extract all entities from text"""
        return {
            'location': self.extract_location(text),
            'date_ref': self.extract_date_reference(text),
            'appointment_details': self.extract_appointment_details(text),
            'event_id': self.extract_event_id(text, context)
        }
