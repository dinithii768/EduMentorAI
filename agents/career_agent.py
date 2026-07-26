"""
EduMentor AI - Career Agent
Provides personalized career guidance and planning

Patterns Used:
1. Planning/Task-Decomposition Pattern
2. Tool-Use Pattern

Model: Claude 3 Haiku (OpenRouter)
Why: Career planning requires higher reasoning quality,
     nuanced understanding of student situations,
     structured multi-step plan generation
"""

from typing import Dict, Any, List
from utils.message_protocol import (
    AgentMessage, MessageType, AgentRole
)
from utils.model_router import ModelRouter
from utils.helpers import clean_response, truncate_text
from rag.retriever import RAGRetriever


class CareerAgent:
    """
    Career Guidance Agent

    Planning Pattern Implementation:
    1. Decompose: Break career question into sub-tasks
       - Current situation assessment
       - Goal identification
       - Gap analysis
       - Action plan creation
    2. Execute each sub-task
    3. Synthesize into coherent career plan
    """

    SYSTEM_PROMPT = """You are EduMentor AI's Career Guidance 
Specialist for Sri Lankan IT and education sector.

Your expertise:
- IT career paths in Sri Lanka (local + remote)
- Salary ranges and growth trajectories
- Required skills and certifications
- Job market trends in Sri Lanka
- University to career transition guidance
- Remote work opportunities for Sri Lankans

Your approach (Planning Pattern):
1. ASSESS: Understand student's current situation
2. IDENTIFY: Clarify their career goals
3. ANALYZE: Find gaps between current and goal state
4. PLAN: Create actionable step-by-step roadmap
5. MOTIVATE: Encourage with realistic expectations

Always include:
- Specific salary ranges in LKR and USD
- Timeline for career progression
- Top companies in Sri Lanka hiring for this role
- First 3 concrete actions the student can take TODAY
- Free/affordable resources available in Sri Lanka

Be realistic but encouraging. Sri Lankan IT sector has
excellent opportunities both locally and remotely."""

    def __init__(
        self,
        retriever: RAGRetriever,
        model_router: ModelRouter
    ):
        self.retriever = retriever
        self.model_router = model_router
        self.agent_role = AgentRole.CAREER_AGENT

    def process(
        self,
        message: AgentMessage
    ) -> AgentMessage:
        """
        Process career guidance request.

        Planning Pattern:
        Phase 1: Decompose the career question
        Phase 2: Retrieve relevant career info
        Phase 3: Generate structured career plan
        """

        query = message.content
        session_id = message.session_id
        history = message.conversation_history

        # PHASE 1: DECOMPOSE - Break down the request
        sub_tasks = self._decompose_career_query(query)

        # PHASE 2: RETRIEVE - Get career knowledge
        retrieval_result = self.retriever.retrieve(
            query=query,
            top_k=5,
            domain_hint="careers"
        )

        # Also retrieve IT paths if relevant
        it_retrieval = self.retriever.retrieve(
            query=query,
            top_k=3,
            domain_hint="it_paths"
        )

        # Combine contexts
        context = retrieval_result.get("context", "")
        it_context = it_retrieval.get("context", "")
        combined_context = f"{context}\n\n{it_context}"

        sources = (
            retrieval_result.get("sources", []) +
            it_retrieval.get("sources", [])
        )

        # PHASE 3: GENERATE - Create career plan
        history_str = self._format_history(history)

        messages = [
            {
                "role": "system",
                "content": self.SYSTEM_PROMPT
            },
            {
                "role": "user",
                "content": self._build_career_prompt(
                    query,
                    combined_context,
                    sub_tasks,
                    history_str
                )
            }
        ]

        try:
            response_text = self.model_router.complete(
                task="career_agent",
                messages=messages,
                max_tokens=2048
            )
        except Exception as e:
            # Fallback to Groq
            try:
                response_text = self.model_router.complete(
                    task="rag_agent",
                    messages=messages,
                    max_tokens=1024
                )
            except Exception as e2:
                response_text = (
                    "I can help with career guidance. "
                    "Please check your API keys and "
                    "try again."
                )

        return AgentMessage(
            message_type=MessageType.PLAN_RESULT,
            sender=AgentRole.CAREER_AGENT,
            receiver=AgentRole.ORCHESTRATOR,
            content=clean_response(response_text),
            session_id=session_id,
            parent_message_id=message.message_id,
            payload={
                "sources": sources,
                "sub_tasks": sub_tasks,
                "pattern": "planning"
            },
            metadata={
                "model": "claude-3-haiku / llama-3.1-8b",
                "provider": "openrouter / groq",
                "pattern": "Planning + Task-Decomposition"
            }
        )

    def _decompose_career_query(
        self,
        query: str
    ) -> List[str]:
        """
        Decompose career query into sub-tasks.
        Planning Pattern: Task Decomposition
        """
        query_lower = query.lower()

        sub_tasks = []

        # Identify what aspects to cover
        if any(w in query_lower for w in [
            "salary", "earn", "pay", "income", "money"
        ]):
            sub_tasks.append("salary_analysis")

        if any(w in query_lower for w in [
            "how", "start", "begin", "learn", "skill"
        ]):
            sub_tasks.append("skill_roadmap")

        if any(w in query_lower for w in [
            "job", "company", "hire", "work", "employ"
        ]):
            sub_tasks.append("job_market_analysis")

        if any(w in query_lower for w in [
            "remote", "abroad", "foreign", "international"
        ]):
            sub_tasks.append("remote_opportunities")

        if any(w in query_lower for w in [
            "certif", "course", "degree", "qualif"
        ]):
            sub_tasks.append("certification_guidance")

        # Default sub-tasks
        if not sub_tasks:
            sub_tasks = [
                "career_overview",
                "skill_roadmap",
                "job_market_analysis"
            ]

        return sub_tasks

    def _build_career_prompt(
        self,
        query: str,
        context: str,
        sub_tasks: List[str],
        history: str
    ) -> str:
        """Build career guidance prompt."""
        task_instructions = {
            "salary_analysis": (
                "Include detailed salary ranges "
                "in both LKR and USD"
            ),
            "skill_roadmap": (
                "Provide a month-by-month learning roadmap"
            ),
            "job_market_analysis": (
                "Name specific Sri Lankan companies hiring"
            ),
            "remote_opportunities": (
                "Include platforms for remote work"
            ),
            "certification_guidance": (
                "List specific certifications with costs"
            ),
            "career_overview": (
                "Give complete career path overview"
            )
        }

        focus_areas = "\n".join([
            f"- {task_instructions.get(t, t)}"
            for t in sub_tasks
        ])

        prompt = ""
        if history:
            prompt += f"Conversation so far:\n{history}\n\n"

        prompt += f"""Knowledge Base Information:
{context}

Student Career Question: {query}

Please focus on these aspects:
{focus_areas}

Provide a structured career guidance response with:
1. 📊 Career Overview
2. 💰 Salary Expectations (LKR + USD)
3. 🛤️ Step-by-Step Roadmap
4. 🏢 Top Companies in Sri Lanka
5. ✅ Your Next 3 Actions (start today)"""

        return prompt

    def _format_history(
        self,
        history: List[Dict]
    ) -> str:
        """Format conversation history."""
        if not history:
            return ""
        recent = history[-4:]
        formatted = []
        for turn in recent:
            role = "Student" if turn.get(
                "role"
            ) == "user" else "EduMentor"
            content = truncate_text(
                turn.get("content", ""), 50
            )
            formatted.append(f"{role}: {content}")
        return "\n".join(formatted)