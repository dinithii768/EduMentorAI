"""
EduMentor AI - Reflection Agent
Self-critique and response improvement

Pattern Used: Reflection/Self-Critique Pattern
- Reviews agent responses for quality
- Identifies missing information
- Suggests improvements
- Ensures accuracy for Sri Lankan context

Model: Llama 3.1 70B (Groq)
Why: Strong reasoning needed for critique,
     70B has better judgment than 8B,
     Groq keeps it fast despite larger model
"""

from typing import Dict, Any
from utils.message_protocol import (
    AgentMessage, MessageType, AgentRole
)
from utils.model_router import ModelRouter
from utils.helpers import clean_response


class ReflectionAgent:
    """
    Self-Critique and Response Improvement Agent

    Reflection Pattern:
    1. REVIEW: Examine the generated response
    2. CRITIQUE: Identify weaknesses and gaps
    3. IMPROVE: Enhance the response
    4. VALIDATE: Ensure Sri Lanka context accuracy
    """

    REFLECTION_PROMPT = """You are a Quality Assurance 
specialist reviewing responses from EduMentor AI,
an education advisory system for Sri Lankan students.

Your job - REFLECTION PATTERN:
1. REVIEW the original response
2. CHECK for these issues:
   - Missing important information for Sri Lanka context
   - Inaccurate salary figures or requirements
   - Outdated information
   - Unclear or confusing explanations
   - Missing actionable next steps
   - Overly generic (not Sri Lanka specific)

3. IMPROVE the response by:
   - Adding missing critical information
   - Correcting any inaccuracies
   - Making it more actionable
   - Ensuring Sri Lanka specific context

4. OUTPUT the improved response directly
   (not your critique, just the improved answer)

Rules:
- Keep all correct information from original
- Add missing Sri Lanka specific details
- Maintain encouraging, supportive tone
- Keep response well-structured with headers
- Must be practical and actionable
"""

    def __init__(self, model_router: ModelRouter):
        self.model_router = model_router
        self.agent_role = AgentRole.REFLECTION_AGENT

    def process(
        self,
        message: AgentMessage
    ) -> AgentMessage:
        """
        Review and improve a response.

        Reflection Pattern:
        1. Get original response
        2. Critique it
        3. Return improved version
        """

        original_response = message.content
        original_query = message.payload.get(
            "original_query", ""
        )
        session_id = message.session_id

        # Skip reflection for very short responses
        # or error messages
        if (len(original_response) < 100 or
                "error" in original_response.lower()[:50]):
            return AgentMessage(
                message_type=MessageType.REFLECTION_RESULT,
                sender=AgentRole.REFLECTION_AGENT,
                receiver=AgentRole.ORCHESTRATOR,
                content=original_response,
                session_id=session_id,
                parent_message_id=message.message_id,
                payload={"reflected": False},
                metadata={
                    "reason": "skipped - too short or error"
                }
            )

        # Build reflection prompt
        messages = [
            {
                "role": "system",
                "content": self.REFLECTION_PROMPT
            },
            {
                "role": "user",
                "content": self._build_reflection_prompt(
                    original_query,
                    original_response
                )
            }
        ]

        try:
            # Use 70B for better reflection quality
            improved_response = self.model_router.complete(
                task="reflection_agent",
                messages=messages,
                max_tokens=2048
            )

            # Validate improvement
            final_response = self._validate_improvement(
                original_response,
                improved_response
            )

        except Exception as e:
            # If reflection fails, return original
            print(f"⚠️ Reflection failed: {e}")
            final_response = original_response

        return AgentMessage(
            message_type=MessageType.REFLECTION_RESULT,
            sender=AgentRole.REFLECTION_AGENT,
            receiver=AgentRole.ORCHESTRATOR,
            content=clean_response(final_response),
            session_id=session_id,
            parent_message_id=message.message_id,
            payload={
                "reflected": True,
                "original_length": len(original_response),
                "improved_length": len(final_response)
            },
            metadata={
                "model": "llama-3.1-70b-versatile",
                "provider": "groq",
                "pattern": "Reflection/Self-Critique"
            }
        )

    def _build_reflection_prompt(
        self,
        query: str,
        response: str
    ) -> str:
        """Build the reflection prompt."""
        return f"""ORIGINAL STUDENT QUESTION:
{query}

GENERATED RESPONSE TO REVIEW:
{response}

Please review this response and provide an improved 
version that is more accurate, complete, and helpful 
for a Sri Lankan student. Output ONLY the improved 
response, no meta-commentary."""

    def _validate_improvement(
        self,
        original: str,
        improved: str
    ) -> str:
        """
        Validate that improvement is actually better.
        If improved is significantly shorter, use original.
        """
        if not improved or not improved.strip():
            return original

        # If improved is less than 50% of original length
        # something went wrong, use original
        if len(improved) < len(original) * 0.5:
            return original

        return improved