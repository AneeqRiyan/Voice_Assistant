"""
Calendar API client
"""

import requests
from typing import List, Dict, Optional
from datetime import datetime
import json

from config import CALENDAR_API_URL


class CalendarClient:
    """Client for calendar API interactions"""
    
    def __init__(self):
        self.base_url = CALENDAR_API_URL
    
    def create_event(self, title: str, start_time: str, end_time: str = None, 
                     description: str = "", location: str = "") -> Optional[Dict]:
        """
        Create a calendar event
        
        Args:
            title: Event title
            start_time: Start time (ISO format: YYYY-MM-DDTHH:MM)
            end_time: End time (ISO format)
            description: Event description
            location: Event location
            
        Returns:
            Response data or None if failed
        """
        # If end_time not provided, set it 1 hour after start
        if not end_time:
            start_dt = datetime.fromisoformat(start_time)
            from datetime import timedelta
            end_dt = start_dt + timedelta(hours=1)
            end_time = end_dt.isoformat()
        
        payload = {
            "title": title,
            "start_time": start_time,
            "end_time": end_time,
            "description": description,
            "location": location
        }
        
        try:
            response = requests.post(
                self.base_url,
                json=payload,
                headers={"Content-Type": "application/json"},
                timeout=5
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Calendar API error: {e}")
            return None
    
    def get_all_events(self) -> Optional[List[Dict]]:
        """
        Get all calendar events
        
        Returns:
            List of events or None if failed
        """
        try:
            response = requests.get(self.base_url, timeout=5)
            response.raise_for_status()
            data = response.json()
            # Handle both list and dict responses
            if isinstance(data, list):
                return data
            elif isinstance(data, dict) and 'events' in data:
                return data['events']
            return []
        except requests.exceptions.RequestException as e:
            print(f"Calendar API error: {e}")
            return None
    
    def get_event(self, event_id: int) -> Optional[Dict]:
        """
        Get a specific event
        
        Args:
            event_id: Event ID
            
        Returns:
            Event data or None if failed
        """
        try:
            response = requests.get(f"{self.base_url}?id={event_id}", timeout=5)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Calendar API error: {e}")
            return None
    
    def update_event(self, event_id: int, **kwargs) -> Optional[Dict]:
        """
        Update a calendar event
        
        Args:
            event_id: Event ID
            **kwargs: Fields to update (title, location, description, etc.)
            
        Returns:
            Response data or None if failed
        """
        try:
            response = requests.put(
                f"{self.base_url}?id={event_id}",
                json=kwargs,
                headers={"Content-Type": "application/json"},
                timeout=5
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Calendar API error: {e}")
            return None
    
    def delete_event(self, event_id: int) -> bool:
        """
        Delete a calendar event
        
        Args:
            event_id: Event ID
            
        Returns:
            True if successful, False otherwise
        """
        try:
            response = requests.delete(f"{self.base_url}?id={event_id}", timeout=5)
            response.raise_for_status()
            return True
        except requests.exceptions.RequestException as e:
            print(f"Calendar API error: {e}")
            return False
    
    def get_next_event(self) -> Optional[Dict]:
        """
        Get the next upcoming event
        
        Returns:
            Next event or None if no events
        """
        events = self.get_all_events()
        if not events:
            return None
        
        now = datetime.now()
        upcoming = []
        
        for event in events:
            try:
                start_time = datetime.fromisoformat(event['start_time'])
                if start_time > now:
                    upcoming.append(event)
            except:
                pass
        
        if upcoming:
            # Sort by start time and return the first one
            upcoming.sort(key=lambda x: x['start_time'])
            return upcoming[0]
        
        return None
    
    def format_event_for_display(self, event: Dict) -> str:
        """Format event information as readable text"""
        title = event.get('title', 'Untitled')
        start_time = event.get('start_time', '')
        location = event.get('location', '')
        
        try:
            start_dt = datetime.fromisoformat(start_time)
            time_str = start_dt.strftime("%A, %B %d at %I:%M %p")
        except:
            time_str = start_time
        
        location_text = f" at {location}" if location else ""
        return f"{title} on {time_str}{location_text}"
