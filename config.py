"""
EduMentor AI - Configuration
Central configuration for all system components
"""
import os
import streamlit as st

# ============================================================
# APPLICATION METADATA
# ============================================================
APP_NAME = "EduMentor AI"
APP_VERSION = "1.0.0"
APP_DESCRIPTION = "Intelligent Education Advisory System for Sri Lankan Students"
APP_ICON = "🎓"

# ============================================================
# MODEL CONFIGURATION
# Model Selection Strategy:
# - Fast routing/classification → Groq Llama 3.1 8B (ultra-low latency)
# - RAG retrieval + reranking → Groq Llama 3.1 8B (fast, cheap)
# - Deep reasoning/synthesis → OpenRouter Claude 3.5 Haiku (quality)
# - Reflection/critique → OpenRouter Mistral 7B (balanced)
# ============================================================
MODEL_CONFIG = {
    "router": {
        "provider": "groq",
        "model": "llama-3.1-8b-instant",
        "temperature": 0.1,
        "max_tokens": 256,
        "description": "Intent routing - ultra-fast, near-zero cost"
    },
    "rag_agent": {
        "provider": "groq",
        "model": "llama-3.1-8b-instant",
        "temperature": 0.3,
        "max_tokens": 1024,
        "description": "RAG synthesis - fast retrieval responses"
    },
    "career_agent": {
        "provider": "openrouter",
        "model": "anthropic/claude-3-haiku",
        "temperature": 0.5,
        "max_tokens": 2048,
        "description": "Career planning - higher reasoning quality"
    },
    "admission_agent": {
        "provider": "openrouter",
        "model": "anthropic/claude-3-haiku",
        "temperature": 0.3,
        "max_tokens": 2048,
        "description": "Admission guidance - accurate structured output"
    },
    "reflection_agent": {
        "provider": "groq",
        "model": "llama-3.1-70b-versatile",
        "temperature": 0.2,
        "max_tokens": 1024,
        "description": "Self-critique - strong reasoning at moderate cost"
    },
    "orchestrator": {
        "provider": "groq",
        "model": "llama-3.1-8b-instant",
        "temperature": 0.1,
        "max_tokens": 512,
        "description": "Task decomposition - lightweight coordinator"
    }
}

# ============================================================
# RAG CONFIGURATION
# ============================================================
RAG_CONFIG = {
    "embedding_model": "all-MiniLM-L6-v2",
    "chunk_size": 512,
    "chunk_overlap": 64,
    "top_k": 5,
    "similarity_threshold": 0.3,
    "vector_store_path": "./chroma_db",
    "collection_name": "edumentor_kb"
}

# ============================================================
# AGENT COMMUNICATION
# ============================================================
AGENT_CONFIG = {
    "max_iterations": 5,
    "timeout_seconds": 60,
    "retry_attempts": 3
}

# ============================================================
# KNOWLEDGE BASE DOMAINS
# ============================================================
KB_DOMAINS = [
    "universities",
    "courses", 
    "scholarships",
    "careers",
    "it_paths"
]

# ============================================================
# UI CONFIGURATION
# ============================================================
UI_CONFIG = {
    "primary_color": "#667eea",
    "secondary_color": "#764ba2",
    "accent_color": "#f093fb",
    "background_color": "#0a0a1a",
    "card_color": "#1a1a2e",
    "text_color": "#ffffff",
    "success_color": "#00d4aa",
    "warning_color": "#ffd700",
    "error_color": "#ff6b6b"
}

def get_api_keys():
    """Safely retrieve API keys from Streamlit secrets or environment."""
    try:
        groq_key = st.secrets.get("GROQ_API_KEY", os.environ.get("GROQ_API_KEY", ""))
        openrouter_key = st.secrets.get("OPENROUTER_API_KEY", os.environ.get("OPENROUTER_API_KEY", ""))
    except Exception:
        groq_key = os.environ.get("GROQ_API_KEY", "")
        openrouter_key = os.environ.get("OPENROUTER_API_KEY", "")
    
    return {
        "groq": groq_key,
        "openrouter": openrouter_key
    }