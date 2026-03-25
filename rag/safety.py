import logging

logger = logging.getLogger(__name__)

class FinancialSafetySystem:
    def validate_response(self, query: str, llm_response: str) -> dict:
        """Validates the response and triggers Human Handoff if needed."""
        logger.info("Running financial safety and guardrail checks...")
        
        # 1. Human Handoff Logic
        # If the LLM generates these phrases, it implies low confidence or missing data.
        uncertainty_keywords = ["i am not sure", "i cannot verify", "insufficient data", "consult an advisor"]
        
        if any(keyword in llm_response.lower() for keyword in uncertainty_keywords):
            logger.warning("Human Handoff Triggered: High uncertainty detected.")
            return {
                "is_safe": False,
                "requires_handoff": True,
                "safe_response": "⚠️ **HUMAN HANDOFF REQUIRED**: The system could not definitively answer this complex financial query with the provided context. It has been escalated to a human financial analyst for review."
            }

        # 2. Financial Guardrails
        # Rejecting off-topic answers to ensure the system strictly acts as a financial tool.
        forbidden_topics = ["medical", "health advice", "sports", "recipe", "political"]
        
        if any(topic in llm_response.lower() for topic in forbidden_topics):
            logger.error("Guardrail Failed: Off-topic generation detected.")
            return {
                "is_safe": False,
                "requires_handoff": True,
                "safe_response": "⚠️ **GUARDRAIL BLOCKED**: The generated response violated financial compliance guardrails. Escalating to human review."
            }

        # 3. Safe to return
        # If it passes both checks, return the original answer from the LLM.
        return {
            "is_safe": True,
            "requires_handoff": False,
            "safe_response": llm_response
        }

# Create a global instance to be used by the main API
safety_system = FinancialSafetySystem()