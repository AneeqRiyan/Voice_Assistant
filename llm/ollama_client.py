"""
Ollama Client - Interface to local LLM via Ollama

Provides local LLM inference using Ollama (https://ollama.ai)
Supports multiple models with intelligent fallback
"""

import requests
import json
import logging
from typing import Optional, Dict, Any, List
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)


class OllamaClient:
    """Client for Ollama local LLM inference"""

    def __init__(
        self,
        model: str = "mistral",
        base_url: str = "http://localhost:11434",
        timeout: int = 60,
    ):
        """
        Initialize Ollama client

        Args:
            model: Model name (mistral, neural-chat, llama2, etc.)
            base_url: Ollama API base URL
            timeout: Request timeout in seconds
        """
        self.model = model
        self.base_url = base_url
        self.timeout = timeout
        self.available = False
        self._check_availability()
        self._response_cache = {}  # Simple cache for responses

    def _check_availability(self) -> bool:
        """Check if Ollama server is running and model available"""
        try:
            response = requests.get(
                f"{self.base_url}/api/tags",
                timeout=5,
            )
            if response.status_code == 200:
                models = response.json().get("models", [])
                model_names = [m.get("name", "").split(":")[0] for m in models]
                self.available = self.model in model_names
                if self.available:
                    logger.info(f"✓ Ollama available with model: {self.model}")
                else:
                    logger.warning(
                        f"Model '{self.model}' not found. Available: {model_names}"
                    )
            return self.available
        except Exception as e:
            logger.warning(f"⚠ Ollama not available: {str(e)}")
            self.available = False
            return False

    def is_available(self) -> bool:
        """Check if LLM is available"""
        return self.available

    def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 200,
    ) -> Optional[str]:
        """
        Generate text using Ollama

        Args:
            prompt: Input prompt
            system_prompt: System context
            temperature: Creativity level (0.0-1.0)
            max_tokens: Maximum response length

        Returns:
            Generated text or None if error
        """
        if not self.available:
            return None

        # Check cache first
        cache_key = f"{prompt}|{system_prompt}|{temperature}"
        if cache_key in self._response_cache:
            cached_response, timestamp = self._response_cache[cache_key]
            # Cache for 5 minutes
            if datetime.now() - timestamp < timedelta(minutes=5):
                return cached_response

        try:
            # Build full prompt with system context
            full_prompt = prompt
            if system_prompt:
                full_prompt = f"System: {system_prompt}\n\nUser: {prompt}"

            response = requests.post(
                f"{self.base_url}/api/generate",
                json={
                    "model": self.model,
                    "prompt": full_prompt,
                    "stream": False,
                    "temperature": temperature,
                },
                timeout=self.timeout,
            )

            if response.status_code == 200:
                result = response.json().get("response", "").strip()
                # Cache the response
                self._response_cache[cache_key] = (result, datetime.now())
                return result
            else:
                logger.error(f"Ollama error: {response.status_code}")
                return None

        except requests.exceptions.Timeout:
            logger.warning("Ollama request timed out")
            return None
        except Exception as e:
            logger.error(f"Error calling Ollama: {str(e)}")
            return None

    def classify_intent(self, text: str) -> Optional[Dict[str, Any]]:
        """
        Use LLM to classify intent for complex queries

        Args:
            text: User input

        Returns:
            Dict with intent, confidence, reasoning
        """
        system_prompt = """You are an intent classifier for a voice assistant.
Classify the user's intent as one of: WEATHER_QUERY, CALENDAR_CREATE, CALENDAR_LIST, 
CALENDAR_UPDATE, CALENDAR_DELETE, UNKNOWN.

Respond in JSON format: {"intent": "...", "confidence": 0.0-1.0, "reasoning": "..."}"""

        prompt = f"Classify this: {text}"

        response = self.generate(
            prompt,
            system_prompt=system_prompt,
            temperature=0.3,  # Lower temp for classification
            max_tokens=100,
        )

        if response:
            try:
                # Try to parse JSON response
                result = json.loads(response)
                return result
            except json.JSONDecodeError:
                # If not valid JSON, try to extract from text
                logger.warning(f"Could not parse LLM response: {response}")
                return None

        return None

    def extract_entities(self, text: str) -> Optional[Dict[str, Any]]:
        """
        Use LLM to extract entities from complex input

        Args:
            text: User input

        Returns:
            Dict with extracted entities
        """
        system_prompt = """You are an entity extractor for a voice assistant.
Extract from the user's text: location, date, time, title, details.
Handle natural language like "Friday", "next week", "2pm", etc.

Respond in JSON format: {"location": "...", "date": "...", "time": "...", "title": "...", "details": {...}}"""

        prompt = f"Extract entities from: {text}"

        response = self.generate(
            prompt,
            system_prompt=system_prompt,
            temperature=0.2,  # Very low for extraction
            max_tokens=150,
        )

        if response:
            try:
                result = json.loads(response)
                return result
            except json.JSONDecodeError:
                logger.warning(f"Could not parse entities response: {response}")
                return None

        return None

    def generate_response(
        self,
        intent: str,
        context: str,
        constraints: Optional[Dict[str, str]] = None,
    ) -> Optional[str]:
        """
        Generate natural response using LLM

        Args:
            intent: Intent type
            context: Conversation context
            constraints: API response or other constraints

        Returns:
            Generated response
        """
        system_prompt = f"""You are a helpful voice assistant with weather and calendar capabilities.
Intent: {intent}
You should respond naturally and conversationally.
Keep responses concise and friendly.
{f'Constraints: {json.dumps(constraints)}' if constraints else ''}"""

        prompt = f"Context: {context}\n\nGenerate response:"

        response = self.generate(
            prompt,
            system_prompt=system_prompt,
            temperature=0.7,  # Normal for responses
            max_tokens=150,
        )

        return response

    def clarify_ambiguity(self, text: str, options: List[str]) -> Optional[str]:
        """
        Use LLM to resolve ambiguous input

        Args:
            text: Ambiguous user input
            options: Possible interpretations

        Returns:
            Most likely interpretation
        """
        system_prompt = f"""You are a voice assistant's disambiguation module.
Given ambiguous input, select the most likely interpretation.
Options: {', '.join(options)}
Respond with ONLY the selected option, nothing else."""

        prompt = f"User said: {text}"

        response = self.generate(
            prompt,
            system_prompt=system_prompt,
            temperature=0.1,  # Very deterministic
            max_tokens=20,
        )

        if response:
            # Clean response
            response = response.strip().lower()
            for option in options:
                if option.lower() in response:
                    return option
            return response if response in options else None

        return None

    def clear_cache(self):
        """Clear response cache"""
        self._response_cache.clear()
        logger.info("LLM response cache cleared")

    def get_cache_size(self) -> int:
        """Get number of cached responses"""
        return len(self._response_cache)

    def __repr__(self) -> str:
        status = "✓" if self.available else "✗"
        return f"OllamaClient({status} {self.model})"
