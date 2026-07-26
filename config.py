"""
EduMentor AI - Configuration
Developer: Sharadha Pathirana
"""
import os
import streamlit as st
from dotenv import load_dotenv

# Load .env file FIRST
load_dotenv()

# ============================================================
# APPLICATION METADATA
# ============================================================
APP_NAME = "EduMentor AI"
APP_VERSION = "1.0.0"
APP_DESCRIPTION = "Intelligent Education Advisory System for Sri Lankan Students"
APP_ICON = "🎓"
APP_DEVELOPER = "Sharadha Pathirana"

# ============================================================
# MODEL CONFIGURATION - UPDATED 2025
# ============================================================
MODEL_CONFIG = {
    "router": {
        "provider": "groq",
        "model": "llama-3.1-8b-instant",
        "temperature": 0.1,
        "max_tokens": 256,
        "description": "Intent routing - ultra-fast"
    },
    "rag_agent": {
        "provider": "groq",
        "model": "llama-3.1-8b-instant",
        "temperature": 0.3,
        "max_tokens": 1024,
        "description": "RAG synthesis - fast retrieval"
    },
    "career_agent": {
        "provider": "groq",
        "model": "llama-3.3-70b-versatile",
        "temperature": 0.5,
        "max_tokens": 2048,
        "description": "Career planning - quality reasoning"
    },
    "admission_agent": {
        "provider": "groq",
        "model": "llama-3.3-70b-versatile",
        "temperature": 0.3,
        "max_tokens": 2048,
        "description": "Admission guidance - accurate output"
    },
    "reflection_agent": {
        "provider": "groq",
        "model": "llama-3.3-70b-versatile",
        "temperature": 0.2,
        "max_tokens": 1024,
        "description": "Self-critique - quality review"
    },
    "orchestrator": {
        "provider": "groq",
        "model": "llama-3.1-8b-instant",
        "temperature": 0.1,
        "max_tokens": 512,
        "description": "Lightweight coordinator"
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

def get_api_keys():
    """Get API keys from .env, environment, or Streamlit secrets."""
    groq_key = ""
    openrouter_key = ""

    # Priority 1: Environment variables (.env loaded by dotenv)
    groq_key = os.environ.get("GROQ_API_KEY", "")
    openrouter_key = os.environ.get("OPENROUTER_API_KEY", "")

    # Priority 2: Streamlit secrets (for cloud deployment)
    if not groq_key:
        try:
            groq_key = st.secrets.get("GROQ_API_KEY", "")
        except Exception:
            pass

    if not openrouter_key:
        try:
            openrouter_key = st.secrets.get("OPENROUTER_API_KEY", "")
        except Exception:
            pass

    return {
        "groq": groq_key,
        "openrouter": openrouter_key
    }