"""
Weather API client
"""

import requests
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import json
import os

from config import WEATHER_API_URL


class WeatherClient:
    """Client for weather API interactions"""
    
    def __init__(self):
        self.cache = {}
        self.cache_duration = 3600  # 1 hour in seconds
        self.load_cache()
    
    def load_cache(self):
        """Load cache from file if it exists"""
        cache_file = "data/weather_cache.json"
        if os.path.exists(cache_file):
            try:
                with open(cache_file, 'r') as f:
                    data = json.load(f)
                    for key, value in data.items():
                        # Check if cache is still valid
                        timestamp = value.get('timestamp')
                        if timestamp and datetime.fromtimestamp(timestamp) > datetime.now() - timedelta(seconds=self.cache_duration):
                            self.cache[key] = value
            except:
                pass
    
    def save_cache(self):
        """Save cache to file"""
        os.makedirs("data", exist_ok=True)
        cache_file = "data/weather_cache.json"
        try:
            with open(cache_file, 'w') as f:
                json.dump(self.cache, f)
        except:
            pass
    
    def get_forecast(self, place: str) -> Optional[Dict]:
        """
        Get weather forecast for a place
        
        Args:
            place: Location name (e.g., "Marburg")
            
        Returns:
            Dict with forecast data or None if request fails
        """
        # Check cache first
        if place in self.cache:
            cached_data = self.cache[place]
            timestamp = cached_data.get('timestamp')
            if timestamp and datetime.fromtimestamp(timestamp) > datetime.now() - timedelta(seconds=self.cache_duration):
                return cached_data.get('data')
        
        try:
            response = requests.post(
                WEATHER_API_URL,
                data={"place": place},
                timeout=5
            )
            response.raise_for_status()
            data = response.json()
            
            # Cache the result
            self.cache[place] = {
                'data': data,
                'timestamp': datetime.now().timestamp()
            }
            self.save_cache()
            
            return data
        except requests.exceptions.RequestException as e:
            print(f"Weather API error: {e}")
            return None
    
    def get_weather_for_day(self, place: str, day_index: int) -> Optional[Dict]:
        """
        Get weather for a specific day
        
        Args:
            place: Location name
            day_index: Day index (0=today, 1=tomorrow, ..., 6=6 days from now)
            
        Returns:
            Weather data for the day or None
        """
        forecast = self.get_forecast(place)
        if not forecast or 'forecast' not in forecast:
            return None
        
        if 0 <= day_index < len(forecast['forecast']):
            return forecast['forecast'][day_index]
        
        return None
    
    def get_temperature_range(self, place: str, day_index: int) -> Optional[Dict]:
        """Get min/max temperature for a day"""
        weather = self.get_weather_for_day(place, day_index)
        if weather and 'temperature' in weather:
            return weather['temperature']
        return None
    
    def get_condition(self, place: str, day_index: int) -> Optional[str]:
        """Get weather condition for a day"""
        weather = self.get_weather_for_day(place, day_index)
        if weather and 'weather' in weather:
            return weather['weather']
        return None
    
    def get_day_name(self, day_index: int) -> str:
        """Get day name from index"""
        days = ["today", "tomorrow"]
        if day_index < len(days):
            return days[day_index]
        
        target_date = datetime.now() + timedelta(days=day_index)
        return target_date.strftime("%A").lower()
    
    def format_weather_response(self, place: str, day_index: int, include_location: bool = True) -> str:
        """Format weather information as readable text"""
        temp_range = self.get_temperature_range(place, day_index)
        condition = self.get_condition(place, day_index)
        day_name = self.get_day_name(day_index)
        
        if not temp_range or not condition:
            return f"I couldn't get weather information for {place}."
        
        min_temp = temp_range.get('min')
        max_temp = temp_range.get('max')
        
        location_text = f" in {place}" if include_location else ""
        response = f"The weather {day_name}{location_text} will be {condition} with temperatures between {min_temp} and {max_temp} degrees Celsius."
        
        return response
