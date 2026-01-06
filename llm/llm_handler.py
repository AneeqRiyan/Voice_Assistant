"""
LLM Handler - Hybrid routing between patterns and LLM

Intelligently decides when to use pattern-based classification (fast)
vs LLM-based classification (accurate for complex cases)
"""

import logging
from typing import Optional, Tuple, Dict, Any
from nlu.intent_classifier import IntentClassifier
from llm.ollama_client import OllamaClient

logger = logging.getLogger(__name__)


class LLMHandler:
    """Hybrid LLM + Pattern handler for intent classification"""

    # Confidence threshold for pattern matching
    PATTERN_CONFIDENCE_THRESHOLD = 0.7
    # Minimum words for "complex" query
    COMPLEXITY_WORD_COUNT = 15

    def __init__(
        self,
        use_llm: bool = True,
        use_fallback: bool = True,
        llm_model: str = "mistral",
    ):
        """
        Initialize hybrid handler

        Args:
            use_llm: Enable LLM-based classification
            use_fallback: Fall back to patterns if LLM unavailable
            llm_model: Ollama model to use
        """
        self.pattern_classifier = IntentClassifier()
        self.use_llm = use_llm
        self.use_fallback = use_fallback

        # Initialize LLM if requested
        self.llm_client = None
        if use_llm:
            try:
                self.llm_client = OllamaClient(model=llm_model)
                if self.llm_client.is_available():
                    logger.info("✓ LLM handler initialized with Ollama")
                else:
                    logger.warning("⚠ Ollama not available, using patterns only")
                    self.llm_client = None
            except Exception as e:
                logger.warning(f"Could not initialize LLM: {e}")
                self.llm_client = None

    def is_complex_query(self, text: str) -> bool:
        """
        Determine if query is complex enough for LLM

        Simple indicators:
        - Short text with clear keywords
        - Matches known patterns well

        Complex indicators:
        - Long text
        - Natural language phrasing
        - Multiple clauses
        """
        # Quick heuristics for complexity
        word_count = len(text.split())
        has_multiple_conditions = " and " in text.lower() or " but " in text.lower()
        has_questions = text.count("?") > 1
        is_long = word_count > self.COMPLEXITY_WORD_COUNT

        return is_long or has_multiple_conditions or has_questions

    def classify(self, text: str) -> Tuple[str, float]:
        """
        Classify intent using hybrid approach

        Args:
            text: User input

        Returns:
            Tuple of (intent, confidence)
        """
        # Step 1: Try fast pattern matching first
        intent, confidence = self.pattern_classifier.classify(text)
        logger.debug(f"Pattern match: {intent} ({confidence:.2f})")

        # Step 2: If pattern match is good, return it (fast path)
        if confidence >= self.PATTERN_CONFIDENCE_THRESHOLD:
            logger.info(f"✓ Using pattern match: {intent} ({confidence:.2f})")
            return intent, confidence

        # Step 3: If pattern match is weak and LLM available, try LLM
        if self.llm_client and self.is_complex_query(text):
            logger.info("→ Pattern confidence low, trying LLM for complex query")
            llm_result = self.llm_client.classify_intent(text)

            if llm_result:
                llm_intent = llm_result.get("intent", intent).upper()
                llm_confidence = llm_result.get("confidence", 0.5)
                reasoning = llm_result.get("reasoning", "")

                logger.info(
                    f"✓ LLM result: {llm_intent} ({llm_confidence:.2f}) - {reasoning}"
                )

                # Prefer LLM result if it has higher confidence
                if llm_confidence > confidence:
                    return llm_intent, llm_confidence

        # Step 4: Fall back to pattern result
        logger.info(f"✓ Using pattern fallback: {intent} ({confidence:.2f})")
        return intent, confidence

    def get_all_scores(self, text: str) -> Dict[str, float]:
        """
        Get confidence scores for all intents

        Args:
            text: User input

        Returns:
            Dict of intent -> confidence
        """
        # Always use patterns for full scores (faster)
        return self.pattern_classifier.get_all_scores(text)

    def llm_extract_entities(self, text: str) -> Optional[Dict[str, Any]]:
        """
        Use LLM to extract entities if available

        Args:
            text: User input

        Returns:
            Extracted entities or None
        """
        if not self.llm_client:
            return None

        return self.llm_client.extract_entities(text)

    def llm_generate_response(
        self,
        intent: str,
        context: str,
        constraints: Optional[Dict[str, str]] = None,
    ) -> Optional[str]:
        """
        Use LLM to generate response if available

        Args:
            intent: Detected intent
            context: Conversation context
            constraints: API responses or other constraints

        Returns:
            Generated response or None
        """
        if not self.llm_client:
            return None

        return self.llm_client.generate_response(intent, context, constraints)

    def is_llm_available(self) -> bool:
        """Check if LLM is available"""
        return self.llm_client is not None and self.llm_client.is_available()

    def disable_llm(self):
        """Disable LLM, use patterns only"""
        self.llm_client = None
        logger.info("LLM disabled, using patterns only")

    def enable_llm(self, model: str = "mistral") -> bool:
        """
        Enable LLM with specified model

        Args:
            model: Ollama model name

        Returns:
            True if LLM initialized successfully
        """
        try:
            self.llm_client = OllamaClient(model=model)
            if self.llm_client.is_available():
                logger.info(f"✓ LLM enabled: {model}")
                return True
            else:
                logger.warning(f"⚠ Model '{model}' not available")
                return False
        except Exception as e:
            logger.error(f"Could not enable LLM: {e}")
            return False

    def get_status(self) -> Dict[str, Any]:
        """Get current handler status"""
        return {
            "use_llm": self.use_llm,
            "llm_available": self.is_llm_available(),
            "llm_model": self.llm_client.model if self.llm_client else None,
            "pattern_threshold": self.PATTERN_CONFIDENCE_THRESHOLD,
            "complexity_threshold": self.COMPLEXITY_WORD_COUNT,
            "llm_cache_size": self.llm_client.get_cache_size()
            if self.llm_client
            else 0,
        }

    def __repr__(self) -> str:
        llm_status = "✓ LLM" if self.is_llm_available() else "✗ Patterns only"
        return f"LLMHandler({llm_status})"
