"""
EduMentor AI - RAG Agent
Retrieves relevant knowledge and synthesizes answers

Patterns Used:
1. ReAct Pattern: Reason → Act → Observe → Reason
2. Tool-Use Pattern: Uses vector store as a tool

Model: Llama 3.1 8B (Groq)
Why: Fast retrieval synthesis, sufficient quality,
     near-zero cost for frequent retrieval calls
"""

from typing import Dict, Any, List
from utils.message_protocol import (
    AgentMessage, MessageType, AgentRole
)
from utils.model_router import ModelRouter
from utils.helpers import clean_response, truncate_text
from rag.retriever import RAGRetriever


class RAGAgent:
    """
    RAG Agent - Knowledge Retrieval and Synthesis

    ReAct Pattern:
    - Reason: Analyze query to plan retrieval
    - Act: Query vector store
    - Observe: Evaluate retrieved docs
    - Reason: Synthesize final answer

    Tool-Use Pattern:
    - Tool 1: Vector store similarity search
    - Tool 2: Domain-specific retrieval
    - Tool 3: Context builder
    """

    SYSTEM_PROMPT = """You are EduMentor AI's Knowledge Agent, 
specializing in Sri Lankan higher education information.

Your role:
- Answer questions using the provided knowledge base context
- Focus on accurate, helpful information for Sri Lankan students
- Include specific details: fees, requirements, contacts when available
- If context doesn't cover the question, say so clearly
- Always be encouraging and supportive to students

Format your responses:
- Use clear headings and bullet points
- Include specific numbers/dates when available
- End with an actionable next step for the student
"""

    def __init__(
        self,
        retriever: RAGRetriever,
        model_router: ModelRouter
    ):
        self.retriever = retriever
        self.model_router = model_router
        self.agent_role = AgentRole.RAG_AGENT

    def process(
        self,
        message: AgentMessage
    ) -> AgentMessage:
        """
        Process a retrieval request.

        ReAct Implementation:
        Step 1 - REASON: What does this query need?
        Step 2 - ACT: Retrieve relevant documents
        Step 3 - OBSERVE: Are results sufficient?
        Step 4 - REASON: Synthesize answer
        """

        query = message.content
        session_id = message.session_id
        history = message.conversation_history

        # STEP 1: REASON - Analyze query
        domain_hint = message.payload.get("domain_hint")

        # STEP 2: ACT - Retrieve documents (Tool Use)
        retrieval_result = self.retriever.retrieve(
            query=query,
            top_k=5,
            domain_hint=domain_hint
        )

        context = retrieval_result.get("context", "")
        sources = retrieval_result.get("sources", [])
        num_retrieved = retrieval_result.get(
            "num_retrieved", 0
        )
        avg_similarity = retrieval_result.get(
            "avg_similarity", 0
        )

        # STEP 3: OBSERVE - Check quality
        if num_retrieved == 0 or avg_similarity < 0.2:
            # Low quality retrieval - use general knowledge
            context = (
                "No highly relevant documents found. "
                "Using general knowledge about "
                "Sri Lankan education."
            )

        # STEP 4: REASON - Build and send to LLM
        chat_history_str = self._format_history(history)

        messages = [
            {"role": "system", "content": self.SYSTEM_PROMPT},
            {
                "role": "user",
                "content": self._build_prompt(
                    query, context, chat_history_str
                )
            }
        ]

        # Call model (Llama 3.1 8B via Groq)
        try:
            response_text = self.model_router.complete(
                task="rag_agent",
                messages=messages
            )
        except Exception as e:
            response_text = (
                f"I found relevant information but "
                f"encountered an issue synthesizing it. "
                f"Error: {str(e)[:100]}"
            )

        # Create response message
        return AgentMessage(
            message_type=MessageType.RETRIEVAL_RESULT,
            sender=AgentRole.RAG_AGENT,
            receiver=AgentRole.ORCHESTRATOR,
            content=clean_response(response_text),
            session_id=session_id,
            parent_message_id=message.message_id,
            payload={
                "sources": sources,
                "num_retrieved": num_retrieved,
                "avg_similarity": avg_similarity,
                "detected_domain": retrieval_result.get(
                    "detected_domain"
                )
            },
            metadata={
                "model": "llama-3.1-8b-instant",
                "provider": "groq",
                "pattern": "ReAct + Tool-Use"
            }
        )

    def _build_prompt(
        self,
        query: str,
        context: str,
        history: str
    ) -> str:
        """Build the RAG prompt."""
        prompt = ""

        if history:
            prompt += f"Previous conversation:\n{history}\n\n"

        prompt += f"""Using the following knowledge base information, 
answer the student's question comprehensively.

{context}

Student's Question: {query}

Please provide a helpful, accurate answer based on the 
knowledge base above. Include specific details relevant 
to Sri Lankan students."""

        return prompt

    def _format_history(
        self,
        history: List[Dict]
    ) -> str:
        """Format conversation history."""
        if not history:
            return ""

        recent = history[-4:]  # Last 2 turns
        formatted = []
        for turn in recent:
            role = "Student" if turn.get(
                "role"
            ) == "user" else "EduMentor"
            content = truncate_text(
                turn.get("content", ""), 60
            )
            formatted.append(f"{role}: {content}")

        return "\n".join(formatted)