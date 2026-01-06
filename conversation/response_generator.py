"""
Response generation engine
"""

from typing import Dict, Optional
from api.weather_api import WeatherClient
from api.calendar_api import CalendarClient
from nlu.entity_extractor import EntityExtractor
from utils.date_parser import DateParser
from datetime import datetime


class ResponseGenerator:
    """Generate natural language responses"""
    
    def __init__(self):
        self.weather_client = WeatherClient()
        self.calendar_client = CalendarClient()
        self.entity_extractor = EntityExtractor()
    
    def handle_weather_query(self, text: str, context: Dict = None) -> str:
        """Handle weather-related queries"""
        # Extract location
        location = self.entity_extractor.extract_location(text)
        
        # If no location found, try to use context
        if not location and context and context.get('last_location'):
            location = context['last_location']
        
        if not location:
            return "I didn't catch which location you're asking about. Can you specify a city or region?"
        
        # Extract date reference
        date_ref = self.entity_extractor.extract_date_reference(text)
        if not date_ref:
            date_ref = "today"
        
        # Parse day index for forecast
        day_index = DateParser.parse_day_of_forecast(date_ref)
        
        # Get weather response
        response = self.weather_client.format_weather_response(location, day_index, include_location=True)
        
        return response
    
    def handle_calendar_create(self, text: str, context: Dict = None) -> str:
        """Handle calendar event creation"""
        details = self.entity_extractor.extract_appointment_details(text)
        
        if not details.get('title'):
            return "I need to know what the appointment is called. Can you tell me the title?"
        
        # Extract or use default date/time
        appt_date = details.get('date')
        if not appt_date:
            appt_date = datetime.now()
        
        appt_time = details.get('time', '10:00')
        location = details.get('location', '')
        
        # Format ISO datetime
        start_time = appt_date.replace(hour=int(appt_time.split(':')[0]), 
                                       minute=int(appt_time.split(':')[1])).isoformat()
        
        # Create event
        result = self.calendar_client.create_event(
            title=details['title'],
            start_time=start_time,
            location=location
        )
        
        if result:
            event_id = result.get('id') or result.get('event_id')
            if context:
                context['last_created_event_id'] = event_id
            return f"I've created an appointment titled '{details['title']}' on {appt_date.strftime('%A, %B %d')} at {appt_time}."
        else:
            return "I couldn't create the appointment. Please try again."
    
    def handle_calendar_list(self, text: str, context: Dict = None) -> str:
        """Handle calendar event listing"""
        if 'next' in text.lower():
            # Get next event
            event = self.calendar_client.get_next_event()
            if event:
                formatted = self.calendar_client.format_event_for_display(event)
                return f"Your next appointment is {formatted}."
            else:
                return "You don't have any upcoming appointments."
        else:
            # List all events
            events = self.calendar_client.get_all_events()
            if not events:
                return "You don't have any appointments scheduled."
            
            event_list = '\n'.join([self.calendar_client.format_event_for_display(e) for e in events[:5]])
            return f"Here are your appointments:\n{event_list}"
    
    def handle_calendar_delete(self, text: str, context: Dict = None) -> str:
        """Handle calendar event deletion"""
        event_id = self.entity_extractor.extract_event_id(text, context)
        
        if not event_id:
            return "I need to know which appointment to delete. Can you specify?"
        
        success = self.calendar_client.delete_event(event_id)
        
        if success:
            return f"I've deleted the appointment."
        else:
            return "I couldn't delete the appointment. Please try again."
    
    def handle_calendar_update(self, text: str, context: Dict = None) -> str:
        """Handle calendar event updates"""
        event_id = self.entity_extractor.extract_event_id(text, context)
        
        if not event_id:
            return "I need to know which appointment to update. Can you specify?"
        
        # Extract what to update
        updates = {}
        
        if 'location' in text.lower() or 'place' in text.lower():
            location = self.entity_extractor.extract_location(text)
            if location:
                updates['location'] = location
        
        if 'title' in text.lower() or 'name' in text.lower():
            title = self.entity_extractor.extract_appointment_details(text).get('title')
            if title:
                updates['title'] = title
        
        if not updates:
            return "I didn't understand what to change. Can you specify what you'd like to update?"
        
        result = self.calendar_client.update_event(event_id, **updates)
        
        if result:
            return f"I've updated the appointment."
        else:
            return "I couldn't update the appointment. Please try again."
    
    def handle_unknown(self, text: str) -> str:
        """Handle unknown intents"""
        return "I'm not sure what you mean. I can help with weather information and calendar appointments."
