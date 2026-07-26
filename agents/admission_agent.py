"""
EduMentor AI - Admission Agent
Handles university admission queries with ReAct pattern

Patterns Used:
1. ReAct Pattern: Reason-Act-Observe loop
2. Tool-Use Pattern: Multiple retrieval tools

Model: Claude 3 Haiku (OpenRouter)
Why: Admission guidance needs accurate structured output,
     precise information about requirements and deadlines
"""

from typing import Dict, Any, List
from utils.message_protocol import (
    AgentMessage, MessageType, AgentRole
)
from utils.model_router import ModelRouter
from utils.helpers import clean_response, truncate_text
from rag.retriever import RAGRetriever


class AdmissionAgent:
    """
    University Admission Guidance Agent

    ReAct Pattern Implementation:
    - Reason: Identify which universities/courses are relevant
    - Act: Retrieve university and course information
    - Observe: Check if information is sufficient
    - Reason: Generate comprehensive admission guidance
    - Act: Also retrieve scholarship info if relevant
    - Observe: Final quality check
    """

    SYSTEM_PROMPT = """You are EduMentor AI's University 
Admission Specialist for Sri Lanka.

Your expertise:
- Sri Lankan government university admissions (UGC)
- Z-score requirements and calculation
- Private university admissions (SLIIT, NSBM, IIT)
- Course selection and specializations  
- Application procedures and deadlines
- Scholarship applications alongside admissions

Your response style:
- Precise and accurate (wrong admission info = student's future)
- Always mention official sources to verify
- Compare options clearly when multiple choices exist
- Consider student's financial situation
- Include both government and private options

Sri Lanka specific knowledge:
- UGC controls government university admissions
- A/L results released August each year
- University selection forms submitted online (ugc.ac.lk)
- Z-scores vary significantly by district
- Mahapola and Bursary scholarships for government students
- Private universities have rolling admissions

Always recommend verifying with official sources:
- UGC: ugc.ac.lk / admission.ugc.ac.lk
- Individual university websites"""

    def __init__(
        self,
        retriever: RAGRetriever,
        model_router: ModelRouter
    ):
        self.retriever = retriever
        self.model_router = model_router
        self.agent_role = AgentRole.ADMISSION_AGENT

    def process(
        self,
        message: AgentMessage
    ) -> AgentMessage:
        """
        Process admission query using ReAct pattern.

        ReAct Loop:
        Reason → Act → Observe → Reason → Act → Observe
        """

        query = message.content
        session_id = message.session_id
        history = message.conversation_history

        # REASON 1: What type of admission query?
        query_analysis = self._analyze_admission_query(query)

        # ACT 1: Retrieve university information
        uni_retrieval = self.retriever.retrieve(
            query=query,
            top_k=5,
            domain_hint="universities"
        )

        # OBSERVE 1: Do we need course info too?
        course_context = ""
        if query_analysis.get("needs_course_info"):
            course_retrieval = self.retriever.retrieve(
                query=query,
                top_k=3,
                domain_hint="courses"
            )
            course_context = course_retrieval.get(
                "context", ""
            )

        # ACT 2: Get scholarship info if relevant
        scholarship_context = ""
        if query_analysis.get("needs_scholarship_info"):
            schol_retrieval = self.retriever.retrieve(
                query=(
                    "university scholarships "
                    "financial aid Sri Lanka"
                ),
                top_k=3,
                domain_hint="scholarships"
            )
            scholarship_context = schol_retrieval.get(
                "context", ""
            )

        # OBSERVE 2: Combine all contexts
        main_context = uni_retrieval.get("context", "")
        combined_context = main_context
        if course_context:
            combined_context += f"\n\n{course_context}"
        if scholarship_context:
            combined_context += (
                f"\n\nSCHOLARSHIP INFORMATION:\n"
                f"{scholarship_context}"
            )

        sources = uni_retrieval.get("sources", [])

        # REASON 2: Generate comprehensive response
        history_str = self._format_history(history)

        messages = [
            {
                "role": "system",
                "content": self.SYSTEM_PROMPT
            },
            {
                "role": "user",
                "content": self._build_admission_prompt(
                    query,
                    combined_context,
                    query_analysis,
                    history_str
                )
            }
        ]

        try:
            response_text = self.model_router.complete(
                task="admission_agent",
                messages=messages,
                max_tokens=2048
            )
        except Exception as e:
            try:
                response_text = self.model_router.complete(
                    task="rag_agent",
                    messages=messages,
                    max_tokens=1024
                )
            except Exception as e2:
                response_text = (
                    "I can help with admission guidance. "
                    "Please ensure your API keys are "
                    "configured correctly."
                )

        return AgentMessage(
            message_type=MessageType.RETRIEVAL_RESULT,
            sender=AgentRole.ADMISSION_AGENT,
            receiver=AgentRole.ORCHESTRATOR,
            content=clean_response(response_text),
            session_id=session_id,
            parent_message_id=message.message_id,
            payload={
                "sources": sources,
                "query_analysis": query_analysis
            },
            metadata={
                "model": "claude-3-haiku / llama-3.1-8b",
                "provider": "openrouter / groq",
                "pattern": "ReAct"
            }
        )

    def _analyze_admission_query(
        self,
        query: str
    ) -> Dict[str, Any]:
        """Analyze what the admission query needs."""
        query_lower = query.lower()

        return {
            "needs_course_info": any(
                w in query_lower for w in [
                    "course", "degree", "program",
                    "subject", "study", "cs", "it",
                    "engineering", "medicine"
                ]
            ),
            "needs_scholarship_info": any(
                w in query_lower for w in [
                    "scholarship", "fee", "cost",
                    "afford", "mahapola", "bursary",
                    "free", "financial"
                ]
            ),
            "is_government_uni": any(
                w in query_lower for w in [
                    "government", "national", "ugc",
                    "colombo", "moratuwa", "peradeniya",
                    "kelaniya", "z-score", "zscore",
                    "free education"
                ]
            ),
            "is_private_uni": any(
                w in query_lower for w in [
                    "private", "sliit", "nsbm", "iit",
                    "fees", "pay", "tuition"
                ]
            ),
            "needs_comparison": any(
                w in query_lower for w in [
                    "compare", "vs", "versus", "better",
                    "difference", "which", "best"
                ]
            )
        }

    def _build_admission_prompt(
        self,
        query: str,
        context: str,
        analysis: Dict,
        history: str
    ) -> str:
        """Build admission guidance prompt."""
        prompt = ""
        if history:
            prompt += f"Previous conversation:\n{history}\n\n"

        prompt += f"""Knowledge Base Information:
{context}

Student's Admission Question: {query}

Please provide comprehensive admission guidance including:
1. 🎓 Relevant Universities/Programs
2. 📋 Entry Requirements (Z-scores, grades, subjects)
3. 💰 Fees and Costs (government vs private)
4. 📅 Application Timeline and Process
5. 🏆 Scholarship Opportunities
6. 🔗 Official Resources to Verify

Important: Always recommend checking 
admission.ugc.ac.lk for government universities."""

        if analysis.get("needs_comparison"):
            prompt += (
                "\n\nPlease include a comparison table "
                "of the options."
            )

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