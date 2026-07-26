"""
EduMentor AI - Message Protocol
Structured A2A (Agent-to-Agent) Communication Protocol

Inspired by MCP (Model Context Protocol) and A2A Protocol
All agents communicate using AgentMessage objects
"""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional
from datetime import datetime
from enum import Enum
import uuid


# ============================================================
# MESSAGE TYPES
# ============================================================
class MessageType(Enum):
    """Types of messages agents can exchange."""
    # Request types
    QUERY = "query"                    # User query
    ROUTE = "route"                    # Routing decision
    RETRIEVE = "retrieve"              # RAG retrieval request
    ANALYZE = "analyze"                # Analysis request
    PLAN = "plan"                      # Planning request
    EXECUTE = "execute"                # Execution request
    REFLECT = "reflect"                # Self-reflection request

    # Response types
    RESPONSE = "response"              # Final response
    RETRIEVAL_RESULT = "retrieval_result"  # RAG results
    ROUTING_DECISION = "routing_decision"  # Router output
    PLAN_RESULT = "plan_result"        # Plan output
    REFLECTION_RESULT = "reflection_result"  # Reflection output
    ERROR = "error"                    # Error message


class AgentRole(Enum):
    """Roles of agents in the system."""
    ORCHESTRATOR = "orchestrator"
    ROUTER = "router"
    RAG_AGENT = "rag_agent"
    CAREER_AGENT = "career_agent"
    ADMISSION_AGENT = "admission_agent"
    REFLECTION_AGENT = "reflection_agent"
    USER = "user"


class QueryIntent(Enum):
    """Detected intents from user queries."""
    UNIVERSITY_INFO = "university_info"
    COURSE_INFO = "course_info"
    SCHOLARSHIP_INFO = "scholarship_info"
    CAREER_GUIDANCE = "career_guidance"
    IT_ROADMAP = "it_roadmap"
    GENERAL_EDUCATION = "general_education"
    COMPARISON = "comparison"
    UNKNOWN = "unknown"


# ============================================================
# CORE MESSAGE DATACLASS
# ============================================================
@dataclass
class AgentMessage:
    """
    Structured message for Agent-to-Agent communication.

    Every agent interaction uses this format.
    Inspired by MCP/A2A protocol standards.
    """
    # Core fields
    message_id: str = field(
        default_factory=lambda: str(uuid.uuid4())[:8]
    )
    message_type: MessageType = MessageType.QUERY
    sender: AgentRole = AgentRole.USER
    receiver: AgentRole = AgentRole.ORCHESTRATOR
    timestamp: str = field(
        default_factory=lambda: datetime.now().isoformat()
    )

    # Content
    content: str = ""
    payload: Dict[str, Any] = field(default_factory=dict)

    # Conversation tracking
    session_id: str = ""
    conversation_history: List[Dict] = field(
        default_factory=list
    )
    parent_message_id: Optional[str] = None

    # Metadata
    metadata: Dict[str, Any] = field(default_factory=dict)
    error: Optional[str] = None
    is_final: bool = False

    def to_dict(self) -> Dict[str, Any]:
        """Convert message to dictionary."""
        return {
            "message_id": self.message_id,
            "message_type": self.message_type.value,
            "sender": self.sender.value,
            "receiver": self.receiver.value,
            "timestamp": self.timestamp,
            "content": self.content,
            "payload": self.payload,
            "session_id": self.session_id,
            "parent_message_id": self.parent_message_id,
            "metadata": self.metadata,
            "error": self.error,
            "is_final": self.is_final
        }

    @classmethod
    def create_query(
        cls,
        content: str,
        session_id: str,
        conversation_history: List[Dict] = None
    ) -> "AgentMessage":
        """Create a user query message."""
        return cls(
            message_type=MessageType.QUERY,
            sender=AgentRole.USER,
            receiver=AgentRole.ORCHESTRATOR,
            content=content,
            session_id=session_id,
            conversation_history=conversation_history or []
        )

    @classmethod
    def create_response(
        cls,
        content: str,
        session_id: str,
        parent_id: str,
        sources: List[Dict] = None,
        metadata: Dict = None
    ) -> "AgentMessage":
        """Create a final response message."""
        return cls(
            message_type=MessageType.RESPONSE,
            sender=AgentRole.ORCHESTRATOR,
            receiver=AgentRole.USER,
            content=content,
            session_id=session_id,
            parent_message_id=parent_id,
            payload={"sources": sources or []},
            metadata=metadata or {},
            is_final=True
        )

    @classmethod
    def create_error(
        cls,
        error_msg: str,
        session_id: str
    ) -> "AgentMessage":
        """Create an error message."""
        return cls(
            message_type=MessageType.ERROR,
            sender=AgentRole.ORCHESTRATOR,
            receiver=AgentRole.USER,
            content=(
                "I encountered an issue. Please try again."
            ),
            session_id=session_id,
            error=error_msg,
            is_final=True
        )


# ============================================================
# MESSAGE LOG
# ============================================================
class MessageLog:
    """
    Tracks all agent messages in a session.
    Used for debugging and sequence diagram generation.
    """

    def __init__(self):
        self.messages: List[AgentMessage] = []

    def add(self, message: AgentMessage):
        """Add message to log."""
        self.messages.append(message)

    def get_sequence(self) -> List[Dict]:
        """Get message sequence for diagram."""
        return [
            {
                "from": msg.sender.value,
                "to": msg.receiver.value,
                "type": msg.message_type.value,
                "content_preview": msg.content[:50],
                "timestamp": msg.timestamp
            }
            for msg in self.messages
        ]

    def clear(self):
        """Clear message log."""
        self.messages = []