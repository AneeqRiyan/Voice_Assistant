"""
Configuration and constants for the Voice Assistant
"""

# API Endpoints
WEATHER_API_URL = "https://api.responsible-nlp.net/weather.php"
CALENDAR_API_URL = "https://api.responsible-nlp.net/calendar.php"

# Speech Configuration
SPEECH_RATE = 150  # Words per minute for TTS
SPEECH_VOLUME = 1.0  # Volume (0.0 to 1.0)

# LLM Configuration (Ollama)
USE_LLM = True  # Enable/disable LLM integration
LLM_MODEL = "mistral"  # Model: mistral, neural-chat, llama2, etc.
LLM_BASE_URL = "http://localhost:11434"  # Ollama server URL
LLM_TIMEOUT = 60  # Request timeout in seconds
LLM_TEMPERATURE = 0.7  # Creativity level (0.0-1.0)
LLM_MAX_TOKENS = 200  # Maximum response length
LLM_PATTERN_THRESHOLD = 0.7  # Use LLM if pattern confidence < this
LLM_COMPLEXITY_WORDS = 15  # Query is complex if > this many words

# Weather Conditions
WEATHER_CONDITIONS = {
    "clear sky": "clear skies",
    "few clouds": "few clouds",
    "scattered clouds": "scattered clouds",
    "broken clouds": "broken clouds",
    "shower rain": "shower rain",
    "rain": "rain",
    "thunderstorm": "thunderstorm",
    "snow": "snow",
    "mist": "mist"
}

# Days of the week
DAYS_OF_WEEK = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]

# Date patterns for natural language
DATE_KEYWORDS = {
    "today": 0,
    "tomorrow": 1,
    "monday": "monday",
    "tuesday": "tuesday",
    "wednesday": "wednesday",
    "thursday": "thursday",
    "friday": "friday",
    "saturday": "saturday",
    "sunday": "sunday",
}

# Intent patterns
INTENT_PATTERNS = {
    "WEATHER_QUERY": [
        r"weather", r"forecast", r"temperature", r"rain", r"snow", r"cloud",
        r"conditions", r"how is the weather", r"what will the weather"
    ],
    "CALENDAR_CREATE": [
        r"add\s+(?:an\s+)?(?:appointment|event|meeting)", r"create\s+(?:an\s+)?(?:appointment|event)",
        r"schedule", r"book"
    ],
    "CALENDAR_LIST": [
        r"(?:what|where|list|show).*(?:appointments|events|meetings)", r"my appointments",
        r"next appointment", r"what do i have", r"my next", r"upcoming"
    ],
    "CALENDAR_DELETE": [
        r"delete.*(?:appointment|event|meeting|previously|last|recent)", 
        r"remove.*(?:appointment|event|meeting)", 
        r"cancel.*(?:appointment|event|meeting)",
        r"delete\s+(?:the\s+)?(?:appointment|event|meeting)", 
        r"(?:delete|remove|cancel)\s+\w+"
    ],
    "CALENDAR_UPDATE": [
        r"change\s+(?:the\s+)?", r"update\s+(?:the\s+)?", r"modify", r"move", r"reschedule"
    ]
}

# Conversation history storage
HISTORY_FILE = "data/conversation.json"
CALENDAR_CONTEXT_FILE = "data/calendar_context.json"
