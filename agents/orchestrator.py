"""
EduMentor AI - Orchestrator Agent
Central coordinator for all agent communications

Patterns Used:
1. Orchestrator-Worker Pattern: Coordinates all agents
2. Router Pattern: Routes to correct specialist agent
3. Planning Pattern: Decomposes complex queries

Model: Llama 3.1 8B (Groq)
Why: Lightweight routing decisions, ultra-low latency,
     coordination doesn't need expensive model

Agent Communication Flow:
User Query
    ↓
Orchestrator (Router Pattern)
    ↓ routes to
    ├── RAG Agent (Knowledge retrieval)
    ├── Career Agent (Career planning)
    └── Admission Agent (University admission)
         ↓
    Reflection Agent (Quality check)
         ↓
    Final Response to User
"""

from typing import Dict, Any, List, Optional, Tuple
from utils.message_protocol import (
    AgentMessage,
    MessageType,
    AgentRole,
    QueryIntent,
    MessageLog
)
from utils.model_router import ModelRouter
from utils.helpers import (
    clean_response,
    generate_session_id,
    format_sources
)
from agents.rag_agent import RAGAgent
from agents.career_agent import CareerAgent
from agents.admission_agent import AdmissionAgent
from agents.reflection_agent import ReflectionAgent
from rag.retriever import RAGRetriever


class OrchestratorAgent:
    """
    Main Orchestrator - Coordinates all agents.

    Implements:
    1. Orchestrator-Worker Pattern
       - Orchestrator: This class
       - Workers: RAGAgent, CareerAgent, AdmissionAgent
       - Quality Control: ReflectionAgent

    2. Router Pattern
       - Routes queries to appropriate specialist
       - Based on intent detection

    3. Planning Pattern
       - Decomposes complex multi-part queries
       - Coordinates multiple agents for complex answers
    """

    # Intent routing rules (Router Pattern)
    INTENT_ROUTING = {
        QueryIntent.CAREER_GUIDANCE: AgentRole.CAREER_AGENT,
        QueryIntent.IT_ROADMAP: AgentRole.CAREER_AGENT,
        QueryIntent.UNIVERSITY_INFO: (
            AgentRole.ADMISSION_AGENT
        ),
        QueryIntent.COURSE_INFO: AgentRole.ADMISSION_AGENT,
        QueryIntent.SCHOLARSHIP_INFO: AgentRole.RAG_AGENT,
        QueryIntent.GENERAL_EDUCATION: AgentRole.RAG_AGENT,
        QueryIntent.COMPARISON: AgentRole.ADMISSION_AGENT,
        QueryIntent.UNKNOWN: AgentRole.RAG_AGENT
    }

    ROUTER_SYSTEM_PROMPT = """You are a query router for 
EduMentor AI, an education advisory system for 
Sri Lankan students.

Classify the user query into EXACTLY ONE category:
- CAREER_GUIDANCE: jobs, salaries, career paths, 
  work experience, companies hiring
- IT_ROADMAP: how to learn programming, tech roadmaps,
  certifications, skills to learn
- UNIVERSITY_INFO: specific universities, admission,
  z-scores, campus life, faculties
- COURSE_INFO: degree programs, curriculum, subjects,
  CS/IT/SE degrees
- SCHOLARSHIP_INFO: scholarships, financial aid, 
  mahapola, bursary, funding
- GENERAL_EDUCATION: general education questions,
  study tips, student life
- COMPARISON: comparing universities, courses, careers
- UNKNOWN: anything else

Respond with ONLY the category name, nothing else."""

    def __init__(
        self,
        retriever: RAGRetriever,
        model_router: ModelRouter
    ):
        self.retriever = retriever
        self.model_router = model_router
        self.message_log = MessageLog()

        # Initialize worker agents
        self.rag_agent = RAGAgent(retriever, model_router)
        self.career_agent = CareerAgent(
            retriever, model_router
        )
        self.admission_agent = AdmissionAgent(
            retriever, model_router
        )
        self.reflection_agent = ReflectionAgent(
            model_router
        )

    def process_query(
        self,
        query: str,
        session_id: str,
        conversation_history: List[Dict] = None,
        use_reflection: bool = True
    ) -> Dict[str, Any]:
        """
        Main entry point for processing user queries.

        Orchestrator-Worker Pattern:
        1. Create structured message
        2. Route to appropriate worker
        3. Apply reflection for quality
        4. Return final response

        Args:
            query: User's question
            session_id: Current session ID
            conversation_history: Chat history
            use_reflection: Apply self-critique

        Returns:
            Dictionary with response and metadata
        """

        history = conversation_history or []

        # Step 1: Create initial message
        user_message = AgentMessage.create_query(
            content=query,
            session_id=session_id,
            conversation_history=history
        )
        self.message_log.add(user_message)

        try:
            # Step 2: ROUTER - Detect intent
            intent = self._detect_intent(
                query, user_message.message_id
            )

            # Step 3: ORCHESTRATOR - Route to worker
            worker_response = self._route_to_worker(
                intent=intent,
                user_message=user_message
            )
            self.message_log.add(worker_response)

            # Step 4: REFLECTION - Quality check
            final_response = worker_response
            if (use_reflection and
                    len(worker_response.content) > 100):
                reflect_message = AgentMessage(
                    message_type=MessageType.REFLECT,
                    sender=AgentRole.ORCHESTRATOR,
                    receiver=AgentRole.REFLECTION_AGENT,
                    content=worker_response.content,
                    session_id=session_id,
                    payload={
                        "original_query": query
                    }
                )
                self.message_log.add(reflect_message)

                reflected = self.reflection_agent.process(
                    reflect_message
                )
                self.message_log.add(reflected)
                final_response = reflected

            # Step 5: Build final response
            sources = worker_response.payload.get(
                "sources", []
            )
            source_text = format_sources(sources)

            final_content = final_response.content
            if source_text:
                final_content += source_text

            # Create final message
            final_message = AgentMessage.create_response(
                content=final_content,
                session_id=session_id,
                parent_id=user_message.message_id,
                sources=sources,
                metadata={
                    "intent": intent.value,
                    "worker_agent": (
                        self.INTENT_ROUTING.get(
                            intent,
                            AgentRole.RAG_AGENT
                        ).value
                    ),
                    "reflected": use_reflection,
                    "message_count": len(
                        self.message_log.messages
                    )
                }
            )
            self.message_log.add(final_message)

            return {
                "response": clean_response(
                    final_message.content
                ),
                "sources": sources,
                "intent": intent.value,
                "agent_used": self.INTENT_ROUTING.get(
                    intent, AgentRole.RAG_AGENT
                ).value,
                "message_flow": (
                    self.message_log.get_sequence()
                ),
                "success": True
            }

        except Exception as e:
            error_msg = str(e)
            print(f"❌ Orchestrator error: {error_msg}")

            error_message = AgentMessage.create_error(
                error_msg=error_msg,
                session_id=session_id
            )
            self.message_log.add(error_message)

            return {
                "response": (
                    "I apologize, I encountered an issue "
                    "processing your question. Please "
                    "check your API keys in the sidebar "
                    "and try again. 🙏"
                ),
                "sources": [],
                "intent": "error",
                "agent_used": "orchestrator",
                "success": False,
                "error": error_msg
            }

    def _detect_intent(
        self,
        query: str,
        parent_id: str
    ) -> QueryIntent:
        """
        Router Pattern: Detect query intent.
        Uses Llama 3.1 8B (ultra-fast, cheap routing)
        """

        # Send routing request message
        route_message = AgentMessage(
            message_type=MessageType.ROUTE,
            sender=AgentRole.ORCHESTRATOR,
            receiver=AgentRole.ROUTER,
            content=query,
            parent_message_id=parent_id
        )
        self.message_log.add(route_message)

        try:
            messages = [
                {
                    "role": "system",
                    "content": self.ROUTER_SYSTEM_PROMPT
                },
                {
                    "role": "user",
                    "content": f"Query: {query}"
                }
            ]

            # Use cheap/fast model for routing
            response = self.model_router.complete(
                task="router",
                messages=messages,
                max_tokens=20
            )

            intent_str = response.strip().upper()

            # Map response to intent
            intent_map = {
                "CAREER_GUIDANCE": (
                    QueryIntent.CAREER_GUIDANCE
                ),
                "IT_ROADMAP": QueryIntent.IT_ROADMAP,
                "UNIVERSITY_INFO": (
                    QueryIntent.UNIVERSITY_INFO
                ),
                "COURSE_INFO": QueryIntent.COURSE_INFO,
                "SCHOLARSHIP_INFO": (
                    QueryIntent.SCHOLARSHIP_INFO
                ),
                "GENERAL_EDUCATION": (
                    QueryIntent.GENERAL_EDUCATION
                ),
                "COMPARISON": QueryIntent.COMPARISON,
                "UNKNOWN": QueryIntent.UNKNOWN
            }

            intent = intent_map.get(
                intent_str, QueryIntent.UNKNOWN
            )

            # Log routing decision
            routing_message = AgentMessage(
                message_type=MessageType.ROUTING_DECISION,
                sender=AgentRole.ROUTER,
                receiver=AgentRole.ORCHESTRATOR,
                content=f"Routed to: {intent.value}",
                payload={"detected_intent": intent.value}
            )
            self.message_log.add(routing_message)

            return intent

        except Exception as e:
            print(f"⚠️ Intent detection failed: {e}")
            return QueryIntent.UNKNOWN

    def _route_to_worker(
        self,
        intent: QueryIntent,
        user_message: AgentMessage
    ) -> AgentMessage:
        """
        Route message to appropriate worker agent.
        Orchestrator-Worker Pattern.
        """

        target_role = self.INTENT_ROUTING.get(
            intent, AgentRole.RAG_AGENT
        )

        # Create worker request message
        worker_request = AgentMessage(
            message_type=MessageType.EXECUTE,
            sender=AgentRole.ORCHESTRATOR,
            receiver=target_role,
            content=user_message.content,
            session_id=user_message.session_id,
            conversation_history=(
                user_message.conversation_history
            ),
            parent_message_id=user_message.message_id,
            payload={
                "intent": intent.value,
                "domain_hint": self._get_domain_hint(intent)
            }
        )
        self.message_log.add(worker_request)

        # Route to correct agent
        if target_role == AgentRole.CAREER_AGENT:
            return self.career_agent.process(worker_request)
        elif target_role == AgentRole.ADMISSION_AGENT:
            return self.admission_agent.process(
                worker_request
            )
        else:
            return self.rag_agent.process(worker_request)

    def _get_domain_hint(
        self,
        intent: QueryIntent
    ) -> Optional[str]:
        """Get RAG domain hint from intent."""
        domain_map = {
            QueryIntent.CAREER_GUIDANCE: "careers",
            QueryIntent.IT_ROADMAP: "it_paths",
            QueryIntent.UNIVERSITY_INFO: "universities",
            QueryIntent.COURSE_INFO: "courses",
            QueryIntent.SCHOLARSHIP_INFO: "scholarships",
        }
        return domain_map.get(intent)

    def clear_message_log(self):
        """Clear message log for new session."""
        self.message_log.clear()

    def get_message_flow(self) -> List[Dict]:
        """Get current message flow."""
        return self.message_log.get_sequence()