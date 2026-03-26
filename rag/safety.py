import logging
import re

logger = logging.getLogger(__name__)

class FinancialSafetySystem:
    def __init__(self):
        # 1. Uncertainty Keywords (Triggers Human Handoff)
        self.handoff_keywords = [
            "i am not sure", 
            "i cannot verify", 
            "insufficient data", 
            "consult an advisor",
            "don't have access",
            "uncertain"
        ]
        
        # 2. Forbidden Topics (Guardrails)
        self.forbidden_topics = ["medical", "health advice", "sports", "recipe", "political"]
        
        # 3. Language Markers (Detects non-English responses like French)
        self.non_english_indicators = [" la ", " le ", " et ", " est ", " que ", " une ", " dans "]

    def validate_response(self, query: str, llm_response: str) -> dict:
        """Validates the response for language, safety, and handoff triggers."""
        logger.info("Running financial safety and guardrail checks...")
        
        res_lower = llm_response.lower()

        # --- CHECK 1: Language Consistency (The French Fix) ---
        if self._detect_non_english(res_lower):
            logger.error("Guardrail Failed: Non-English response detected.")
            return {
                "is_safe": False,
                "requires_handoff": False,
                "safe_response": "⚠️ **SYSTEM ERROR**: I encountered a language processing issue. Please allow me to re-generate that analysis for you in English."
            }

        # --- CHECK 2: Financial Guardrails (Topic Check) ---
        # We check the LLM response to ensure it didn't drift off-topic
        if any(topic in res_lower for topic in self.forbidden_topics):
            logger.error(f"Guardrail Failed: Off-topic generation detected in response.")
            return {
                "is_safe": False,
                "requires_handoff": True,
                "safe_response": "⚠️ **GUARDRAIL BLOCKED**: The generated response violated financial compliance guardrails (Non-financial topic detected). Escalating to human review."
            }

        # --- CHECK 3: Human Handoff Logic (Uncertainty) ---
        if any(keyword in res_lower for keyword in self.handoff_keywords):
            logger.warning("Human Handoff Triggered: High uncertainty detected.")
            return {
                "is_safe": False,
                "requires_handoff": True,
                "safe_response": "⚠️ **HUMAN HANDOFF REQUIRED**: The system could not definitively answer this complex financial query. It has been escalated to a human analyst."
            }

        # --- CHECK 4: Basic PII Masking (Bonus Safety) ---
        # Simple regex to catch potential accidental leaks of phone numbers or credit cards
        # (Very basic version for a capstone)
        safe_output = self._mask_sensitive_patterns(llm_response)

        return {
            "is_safe": True,
            "requires_handoff": False,
            "safe_response": safe_output
        }

    def _detect_non_english(self, text: str) -> bool:
        """Heuristic to catch the agent switching to French or Spanish."""
        # Checks if common foreign 'stop words' appear frequently
        count = sum(1 for marker in self.non_english_indicators if marker in text)
        return count >= 2  # Trigger if 2 or more foreign markers are found

    def _mask_sensitive_patterns(self, text: str) -> str:
        """Masks potential accidental PII leaks like card numbers."""
        # Simple pattern for 16-digit numbers
        card_pattern = r'\b(?:\d[ -]*?){13,16}\b'
        return re.sub(card_pattern, "[SENSITIVE DATA MASKED]", text)

# Global instance for the API
safety_system = FinancialSafetySystem()