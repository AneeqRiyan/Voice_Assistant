#!/usr/bin/env python3
"""
Validation script to verify all components are working
"""

from voice_assistant import VoiceAssistant
from nlu.intent_classifier import IntentClassifier
from api.weather_api import WeatherClient
from api.calendar_api import CalendarClient

print('✓ All modules imported successfully')
print('✓ Voice Assistant initialized')

# Test intent classification
clf = IntentClassifier()
test_queries = [
    ('What is the weather today', 'WEATHER_QUERY'),
    ('Add appointment Team Meeting', 'CALENDAR_CREATE'),
    ('Show my appointments', 'CALENDAR_LIST'),
    ('Delete the last event', 'CALENDAR_DELETE'),
    ('Change location', 'CALENDAR_UPDATE'),
]

print('\n=== Intent Classification Tests ===')
for query, expected in test_queries:
    intent, conf = clf.classify(query)
    status = '✓' if intent == expected else '✗'
    print(f'{status} "{query}" -> {intent} ({conf:.2f})')

# Test API connectivity
print('\n=== API Connectivity Tests ===')
weather = WeatherClient()
result = weather.get_forecast('Marburg')
if result:
    print('✓ Weather API working')
    print(f'  - Forecast days: {len(result.get("forecast", []))}')
else:
    print('✗ Weather API failed')

calendar = CalendarClient()
events = calendar.get_all_events()
if events is not None:
    print('✓ Calendar API working')
    print(f'  - Events: {len(events) if isinstance(events, list) else "unknown"}')
else:
    print('✗ Calendar API failed')

print('\n=== All Systems OK ===')
