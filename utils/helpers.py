"""
EduMentor AI - Helper Utilities
"""

import re
import uuid
from typing import List, Dict, Any
from datetime import datetime


def generate_session_id() -> str:
    """Generate unique session ID."""
    return str(uuid.uuid4())[:12]


def format_sources(sources: List[Dict]) -> str:
    """Format source list for display."""
    if not sources:
        return ""

    formatted = "\n\n📚 **Sources consulted:**\n"
    seen = set()

    for source in sources:
        domain = source.get("domain", "")
        filename = source.get("filename", "")
        key = f"{domain}/{filename}"

        if key not in seen:
            seen.add(key)
            sim = source.get("similarity", "")
            formatted += f"- `{domain}` → {filename}"
            if sim:
                formatted += f" ({sim})"
            formatted += "\n"

    return formatted


def clean_response(text: str) -> str:
    """Clean and format agent response."""
    if not text:
        return ""

    # Remove excessive newlines
    text = re.sub(r'\n{3,}', '\n\n', text)

    # Remove leading/trailing whitespace
    text = text.strip()

    return text


def truncate_text(text: str, max_words: int = 100) -> str:
    """Truncate text to max words."""
    words = text.split()
    if len(words) <= max_words:
        return text
    return " ".join(words[:max_words]) + "..."


def format_timestamp() -> str:
    """Get formatted timestamp."""
    return datetime.now().strftime("%H:%M:%S")


def detect_language_preference(text: str) -> str:
    """Detect if user wants Sinhala or English response."""
    sinhala_indicators = [
        "sinhala", "sinhalen", "සිංහල",
        "mama", "api", "oyata", "kohomada"
    ]
    text_lower = text.lower()
    for indicator in sinhala_indicators:
        if indicator in text_lower:
            return "sinhala"
    return "english"


def build_chat_history_string(
    history: List[Dict],
    max_turns: int = 5
) -> str:
    """Build formatted chat history string."""
    if not history:
        return ""

    recent = history[-max_turns:]
    formatted = []

    for turn in recent:
        role = turn.get("role", "user")
        content = truncate_text(
            turn.get("content", ""), 50
        )
        if role == "user":
            formatted.append(f"Student: {content}")
        else:
            formatted.append(f"EduMentor: {content}")

    return "\n".join(formatted)