"""
Input validation utilities
"""

import re


class Validator:
    """Validation utilities for various inputs"""
    
    @staticmethod
    def is_valid_location(location: str) -> bool:
        """Check if location string is valid"""
        if not location or not isinstance(location, str):
            return False
        if len(location.strip()) < 2:
            return False
        # Allow letters, spaces, and hyphens
        if not re.match(r"^[a-zA-Z\s\-]+$", location):
            return False
        return True
    
    @staticmethod
    def is_valid_title(title: str) -> bool:
        """Check if appointment title is valid"""
        if not title or not isinstance(title, str):
            return False
        if len(title.strip()) < 2:
            return False
        return True
    
    @staticmethod
    def is_valid_time(time_str: str) -> bool:
        """Check if time string is valid (HH:MM format)"""
        return bool(re.match(r"^([0-1]?[0-9]|2[0-3]):[0-5][0-9]$", time_str))
    
    @staticmethod
    def extract_location_from_text(text: str) -> str:
        """Extract location name from text"""
        # Look for location patterns like "in Marburg", "at Frankfurt", etc.
        match = re.search(r"(?:in|at|around)\s+([a-zA-Z\s\-]+?)(?:\?|$|\.)", text)
        if match:
            return match.group(1).strip()
        return None
    
    @staticmethod
    def extract_title_from_text(text: str) -> str:
        """Extract appointment title from text"""
        # Look for patterns like "titled XYZ", "called XYZ", "named XYZ"
        match = re.search(r"(?:titled|called|named)\s+([^.?!]+)", text)
        if match:
            return match.group(1).strip()
        return None
