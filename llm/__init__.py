"""
LLM Module - Local LLM integration

Provides hybrid pattern + LLM-based intent classification
Uses Ollama for local inference
"""

from .ollama_client import OllamaClient
from .llm_handler import LLMHandler

__all__ = ["OllamaClient", "LLMHandler"]
