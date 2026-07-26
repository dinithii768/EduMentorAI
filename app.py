"""
EduMentor AI - Main Streamlit Application
Developer: Sharadha Pathirana
"""

import streamlit as st
import os
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(
    page_title="EduMentor AI | Sri Lankan Education Guide",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

from utils.animations import get_main_css
from utils.helpers import generate_session_id, format_timestamp
from config import get_api_keys, RAG_CONFIG

st.markdown(get_main_css(), unsafe_allow_html=True)


# ============================================================
# SESSION STATE
# ============================================================
def init_session_state():
    defaults = {
        "messages": [],
        "session_id": generate_session_id(),
        "orchestrator": None,
        "rag_ready": False,
        "is_processing": False,
        "total_queries": 0,
        "active_agent": "idle",
        "message_flow": [],
        "api_configured": False,
        "use_reflection": True,
        "show_agent_flow": False
    }
    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val

    # Auto-detect API keys from .env
    keys = get_api_keys()
    if keys.get("groq"):
        os.environ["GROQ_API_KEY"] = keys["groq"]
        st.session_state.api_configured = True
    if keys.get("openrouter"):
        os.environ["OPENROUTER_API_KEY"] = keys["openrouter"]


# ============================================================
# RAG INITIALIZATION
# ============================================================
@st.cache_resource(show_spinner=False)
def initialize_rag_system():
    """Initialize RAG - auto ingest on cloud."""
    try:
        import gc
        gc.collect()

        from rag.embeddings import EmbeddingManager
        from rag.vector_store import VectorStoreManager
        from rag.retriever import RAGRetriever
        from utils.model_router import ModelRouter
        from agents.orchestrator import OrchestratorAgent

        # Step 1: Embeddings
        emb = EmbeddingManager(
            model_name=RAG_CONFIG["embedding_model"]
        )

        # Step 2: Vector Store
        vs = VectorStoreManager(
            persist_directory=RAG_CONFIG["vector_store_path"],
            collection_name=RAG_CONFIG["collection_name"],
            embedding_manager=emb
        )

        # Step 3: Check if empty - auto ingest
        stats = vs.get_collection_stats()

        if stats["total_documents"] == 0:
            st.info(
                "📚 First time setup - Loading knowledge base..."
                " Please wait 2-3 minutes."
            )

            # Auto ingest
            from rag.document_loader import DocumentLoader

            loader = DocumentLoader(
                knowledge_base_path="./knowledge_base",
                chunk_size=512,
                chunk_overlap=64
            )

            documents = loader.load_all_documents()

            if documents:
                vs.add_documents(
                    documents=documents,
                    batch_size=50,
                    show_progress=False
                )
                st.success(
                    f"✅ Loaded {len(documents)} "
                    f"knowledge chunks!"
                )
            else:
                return None, "empty"

        # Step 4: Retriever
        ret = RAGRetriever(
            vector_store=vs,
            top_k=RAG_CONFIG["top_k"],
            similarity_threshold=RAG_CONFIG[
                "similarity_threshold"
            ]
        )

        # Step 5: Model Router
        mr = ModelRouter()

        # Step 6: Orchestrator
        orch = OrchestratorAgent(
            retriever=ret,
            model_router=mr
        )

        gc.collect()
        return orch, "success"

    except Exception as e:
        print(f"❌ Init error: {e}")
        return None, str(e)
# ============================================================
# HERO HEADER
# ============================================================
def render_hero_header():
    st.markdown("""
    <div class="hero-header">
        <div class="hero-particles">
            <div class="hero-particle"></div>
            <div class="hero-particle"></div>
            <div class="hero-particle"></div>
            <div class="hero-particle"></div>
        </div>
        <span class="hero-icon">🎓</span>
        <div class="hero-title">EduMentor AI</div>
        <div class="hero-subtitle">
            Your Intelligent Guide to Sri Lankan Higher Education & IT Careers
        </div>
        <div class="hero-badges">
            <span class="hero-badge">⚡ Multi-Agent AI</span>
            <span class="hero-badge">📚 22+ Knowledge Docs</span>
            <span class="hero-badge">🧠 RAG Powered</span>
            <span class="hero-badge">🇱🇰 Sri Lanka Focused</span>
        </div>
    </div>
    """, unsafe_allow_html=True)


# ============================================================
# STATS ROW
# ============================================================
def render_stats():
    cols = st.columns(4)
    data = [
        ("📚", "22+", "Knowledge Docs"),
        ("🤖", "5", "AI Agents"),
        ("⚡", "3+", "Design Patterns"),
        ("💬", str(st.session_state.total_queries), "Queries Answered")
    ]
    for i, (icon, num, label) in enumerate(data):
        with cols[i]:
            st.markdown(f"""
            <div class="stat-card">
                <div class="stat-icon">{icon}</div>
                <div class="stat-number">{num}</div>
                <div class="stat-label">{label}</div>
            </div>
            """, unsafe_allow_html=True)


# ============================================================
# FEATURES GRID
# ============================================================
def render_features():
    st.markdown("""
    <div class="features-grid">
        <div class="feature-card">
            <span class="feature-icon">🎯</span>
            <div class="feature-title">Smart Intent Routing</div>
            <div class="feature-desc">AI detects question type and routes to the best specialist agent automatically</div>
        </div>
        <div class="feature-card">
            <span class="feature-icon">🔍</span>
            <div class="feature-title">Self-Reflection</div>
            <div class="feature-desc">AI reviews its own answers for accuracy and completeness before responding</div>
        </div>
        <div class="feature-card">
            <span class="feature-icon">📖</span>
            <div class="feature-title">Real Knowledge Base</div>
            <div class="feature-desc">22+ documents covering universities, scholarships, careers and IT roadmaps</div>
        </div>
        <div class="feature-card">
            <span class="feature-icon">🌍</span>
            <div class="feature-title">Sri Lanka Focused</div>
            <div class="feature-desc">Z-scores, UGC admissions, Mahapola, local IT companies and salary data</div>
        </div>
    </div>
    """, unsafe_allow_html=True)


# ============================================================
# FAQ SECTION
# ============================================================
def render_faq():
    st.markdown("### ❓ Frequently Asked Questions")

    faqs = [
        ("What is EduMentor AI?",
         "EduMentor AI is an intelligent multi-agent education advisory system built for Sri Lankan students. It uses Groq and OpenRouter AI models with a RAG knowledge base to provide personalized guidance on universities, courses, scholarships, career paths, and IT learning roadmaps."),
        ("How does the multi-agent system work?",
         "Your question goes through: 1) Router Agent (detects intent using Llama 3.1 8B), 2) Specialist Agent (Career/Admission/RAG Agent), 3) Reflection Agent (reviews answer quality using Llama 3.3 70B). This ensures high-quality, accurate responses."),
        ("What universities are covered?",
         "University of Colombo, University of Moratuwa, University of Peradeniya, SLIIT, and NSBM Green University — with detailed info on admission, Z-scores, fees, courses, and career outcomes."),
        ("Can I ask about scholarships?",
         "Yes! Mahapola Scholarship, University Bursary Scheme, Chevening (UK), MEXT (Japan), Australia Awards, Erasmus Mundus (EU), and private scholarships from Dialog, WSO2, John Keells and more."),
        ("Is EduMentor AI free to use?",
         "Completely free! You just need a free Groq API key from console.groq.com. OpenRouter key is optional for enhanced responses.")
    ]

    for q, a in faqs:
        with st.expander(f"💡 {q}", expanded=False):
            st.markdown(f"""<div style="color: rgba(255,255,255,0.75); font-size: 0.85rem; line-height: 1.8; padding: 0.3rem 0;">{a}</div>""", unsafe_allow_html=True)


# ============================================================
# WELCOME SCREEN
# ============================================================
def render_welcome_screen():
    st.markdown("""
    <div class="welcome-container">
        <span class="welcome-emoji">🎓</span>
        <div class="welcome-title">Welcome to EduMentor AI!</div>
        <div class="welcome-subtitle">
            Ask me anything about Sri Lankan higher education — universities, 
            courses, scholarships, career paths, and IT learning roadmaps.
        </div>
    </div>
    """, unsafe_allow_html=True)

    topics = [
        {"emoji": "🏛️", "title": "University Guide", "desc": "Colombo, Moratuwa, SLIIT, NSBM",
         "query": "Tell me about Computer Science at University of Moratuwa including admission requirements and Z-score"},
        {"emoji": "🎯", "title": "Career Paths", "desc": "Jobs, salaries, companies",
         "query": "What is the career path and salary for a software developer in Sri Lanka?"},
        {"emoji": "🏆", "title": "Scholarships", "desc": "Mahapola, Chevening, MEXT",
         "query": "How do I apply for the Mahapola scholarship? What documents do I need?"},
        {"emoji": "💻", "title": "IT Roadmaps", "desc": "Web, AI/ML, Cloud, Mobile",
         "query": "Give me a complete roadmap to learn AI and machine learning from scratch"},
        {"emoji": "📊", "title": "Compare Options", "desc": "Gov vs Private universities",
         "query": "Compare SLIIT vs NSBM for Computer Science degree"},
        {"emoji": "🌍", "title": "Study Abroad", "desc": "International scholarships",
         "query": "What international scholarships are available for Sri Lankan IT students?"}
    ]

    cols = st.columns(3)
    for i, topic in enumerate(topics):
        with cols[i % 3]:
            st.markdown(f"""
            <div class="topic-card">
                <span class="topic-emoji">{topic['emoji']}</span>
                <div class="topic-title">{topic['title']}</div>
                <div class="topic-desc">{topic['desc']}</div>
            </div>
            """, unsafe_allow_html=True)
            if st.button(f"Ask about {topic['title']}", key=f"topic_{i}", use_container_width=True):
                st.session_state.pending_query = topic["query"]
                st.rerun()

    st.markdown('<hr class="gradient-divider">', unsafe_allow_html=True)
    render_features()
    st.markdown('<hr class="gradient-divider">', unsafe_allow_html=True)
    render_faq()


# ============================================================
# CHAT MESSAGES
# ============================================================
def render_chat_messages():
    for msg in st.session_state.messages:
        role = msg["role"]
        content = msg["content"]
        timestamp = msg.get("time", "")
        agent = msg.get("agent", "")
        intent = msg.get("intent", "")

        if role == "user":
            st.markdown(f"""
            <div class="message-user">
                <div class="message-avatar user">🎓</div>
                <div class="message-role user">You</div>
                <div class="message-content">{content}</div>
                <div class="message-meta">
                    <span class="message-time">{timestamp}</span>
                </div>
            </div>
            """, unsafe_allow_html=True)
        else:
            agent_names = {
                "rag_agent": "📚 Knowledge Agent",
                "career_agent": "💼 Career Agent",
                "admission_agent": "🏛️ Admission Agent"
            }
            agent_display = agent_names.get(agent, "")

            st.markdown(f"""
            <div class="message-assistant">
                <div class="message-avatar assistant">🤖</div>
                <div class="message-role assistant">EduMentor AI</div>
            </div>
            """, unsafe_allow_html=True)

            with st.container():
                st.markdown(content)

            meta_parts = [f'<span class="message-time">{timestamp}</span>']
            if agent_display:
                meta_parts.append(f'<span class="message-agent-badge">{agent_display}</span>')
            if intent:
                meta_parts.append(f'<span class="message-agent-badge">🎯 {intent}</span>')

            st.markdown(f'<div class="message-meta">{"".join(meta_parts)}</div>', unsafe_allow_html=True)


# ============================================================
# AGENT FLOW
# ============================================================
def render_agent_flow(flow):
    if not flow:
        return
    with st.expander("🔄 Agent Communication Flow", expanded=False):
        icons = {"user": "👤", "orchestrator": "🎯", "router": "🔀",
                 "rag_agent": "📚", "career_agent": "💼",
                 "admission_agent": "🏛️", "reflection_agent": "🔍"}
        for step in flow:
            s, r, t = step.get("from", ""), step.get("to", ""), step.get("type", "")
            si = icons.get(s.lower().replace(" ", "_"), "🤖")
            ri = icons.get(r.lower().replace(" ", "_"), "🤖")
            st.markdown(f"""
            <div class="flow-step">
                <span>{si} {s}</span>
                <span class="flow-arrow">→</span>
                <span>{ri} {r}</span>
                <span style="color:rgba(102,126,234,0.5);font-size:0.68rem;">[{t}]</span>
            </div>
            """, unsafe_allow_html=True)


# ============================================================
# FOOTER
# ============================================================
def render_footer():
    st.markdown("---")
    
    fc1, fc2, fc3 = st.columns([1, 2, 1])
    
    with fc2:
        st.markdown(
            "<div style='text-align:center;font-size:2.5rem;'>🎓</div>",
            unsafe_allow_html=True
        )
        st.markdown(
            "<div style='text-align:center;color:rgba(255,255,255,0.4);"
            "font-size:0.78rem;'>Designed & Developed by</div>",
            unsafe_allow_html=True
        )
        st.markdown(
            "<div style='text-align:center;font-size:1.5rem;"
            "font-weight:700;color:#a78bfa;"
            "margin:0.3rem 0;'>Sharadha Pathirana</div>",
            unsafe_allow_html=True
        )
        st.markdown(
            "<div style='text-align:center;color:rgba(255,255,255,0.45);"
            "font-size:0.82rem;margin-bottom:1rem;'>"
            "AI Developer | Computer Science Student | Horizon Campus"
            "</div>",
            unsafe_allow_html=True
        )

        # Badges row
        bc1, bc2, bc3 = st.columns(3)
        with bc1:
            st.markdown(
                "<div style='text-align:center;color:rgba(255,255,255,0.5);"
                "font-size:0.72rem;padding:0.4rem;border:1px solid "
                "rgba(102,126,234,0.25);border-radius:8px;"
                "background:rgba(102,126,234,0.05);'>"
                "🎓 Horizon Campus</div>",
                unsafe_allow_html=True
            )
        with bc2:
            st.markdown(
                "<div style='text-align:center;color:rgba(255,255,255,0.5);"
                "font-size:0.72rem;padding:0.4rem;border:1px solid "
                "rgba(118,75,162,0.25);border-radius:8px;"
                "background:rgba(118,75,162,0.05);'>"
                "🤖 Agentic AI Project</div>",
                unsafe_allow_html=True
            )
        with bc3:
            st.markdown(
                "<div style='text-align:center;color:rgba(255,255,255,0.5);"
                "font-size:0.72rem;padding:0.4rem;border:1px solid "
                "rgba(240,147,251,0.25);border-radius:8px;"
                "background:rgba(240,147,251,0.05);'>"
                "🇱🇰 Made in Sri Lanka</div>",
                unsafe_allow_html=True
            )

        st.markdown("")

        # Tech tags
        tech_tags = [
            "Python 3.11", "Streamlit", "LangChain",
            "LangGraph", "ChromaDB", "Groq API",
            "OpenRouter", "RAG Pipeline", "Multi-Agent",
            "ReAct Pattern"
        ]
        tag_html = "<div style='text-align:center;margin-top:0.5rem;'>"
        for tag in tech_tags:
            tag_html += (
                "<span style='display:inline-block;"
                "background:rgba(102,126,234,0.1);"
                "border:1px solid rgba(102,126,234,0.2);"
                "border-radius:6px;padding:0.2rem 0.6rem;"
                "font-size:0.65rem;color:rgba(255,255,255,0.45);"
                f"margin:0.15rem 0.2rem;'>{tag}</span>"
            )
        tag_html += "</div>"
        st.markdown(tag_html, unsafe_allow_html=True)

        st.markdown("")

        # Copyright
        st.markdown(
            "<div style='text-align:center;color:rgba(255,255,255,0.2);"
            "font-size:0.68rem;margin-top:0.5rem;'>"
            "© 2025 EduMentor AI — Intelligent Education Advisory System"
            "<br>Built with ❤️ by Sharadha Pathirana for Sri Lankan Students"
            "</div>",
            unsafe_allow_html=True
        )

        # Bottom gradient line
        st.markdown(
            "<div style='height:3px;margin-top:1.5rem;"
            "background:linear-gradient(90deg,#667eea,#764ba2,#f093fb);"
            "border-radius:2px;'></div>",
            unsafe_allow_html=True
        )

# ============================================================
# SIDEBAR
# ============================================================
def render_sidebar():
    with st.sidebar:
        st.markdown("""
        <div class="sidebar-header">
            <span class="sidebar-logo">🎓</span>
            <div class="sidebar-title">EduMentor AI</div>
            <div class="sidebar-version">v1.0.0 • Sharadha Pathirana</div>
        </div>
        """, unsafe_allow_html=True)

        # API Keys
        st.markdown("### 🔑 API Configuration")

        keys = get_api_keys()

        if keys.get("groq"):
            st.markdown("""<div class="success-banner">✅ Groq API key loaded from .env</div>""", unsafe_allow_html=True)
            st.session_state.api_configured = True
        else:
            groq_key = st.text_input("Groq API Key", type="password", placeholder="gsk_...", help="Free at console.groq.com")
            if groq_key:
                os.environ["GROQ_API_KEY"] = groq_key
                st.session_state.api_configured = True
                st.markdown("""<div class="success-banner">✅ Groq API connected</div>""", unsafe_allow_html=True)
            else:
                st.markdown("""<div class="info-banner">⚠️ Add Groq API key. Free at console.groq.com</div>""", unsafe_allow_html=True)

        if keys.get("openrouter"):
            st.markdown("""<div class="success-banner">✅ OpenRouter key loaded from .env</div>""", unsafe_allow_html=True)
        else:
            or_key = st.text_input("OpenRouter Key (Optional)", type="password", placeholder="sk-or-...")
            if or_key:
                os.environ["OPENROUTER_API_KEY"] = or_key
                st.markdown("""<div class="success-banner">✅ OpenRouter connected</div>""", unsafe_allow_html=True)

        st.markdown('<hr class="gradient-divider">', unsafe_allow_html=True)

        # Models
        st.markdown("### 🤖 Active Models")
        models = [
            ("⚡", "Llama 3.1 8B", "Groq", "Router + RAG"),
            ("🧠", "Llama 3.3 70B", "Groq", "Reflection"),
            ("📖", "MiniLM-L6-v2", "Local", "Embeddings")
        ]
        for icon, model, provider, task in models:
            st.markdown(f"""
            <div class="model-badge">
                <span>{icon}</span>
                <strong style="flex:1;">{model}</strong>
                <span style="font-size:0.62rem;color:rgba(255,255,255,0.35);">{provider} • {task}</span>
            </div>
            """, unsafe_allow_html=True)

        st.markdown('<hr class="gradient-divider">', unsafe_allow_html=True)

        # Agent Status
        st.markdown("### 🔄 Agent Status")
        agents_info = [
            ("🎯", "Orchestrator", "orchestrator"),
            ("📚", "RAG Agent", "rag_agent"),
            ("💼", "Career Agent", "career_agent"),
            ("🏛️", "Admission Agent", "admission_agent"),
            ("🔍", "Reflection Agent", "reflection_agent")
        ]
        active = st.session_state.active_agent
        for icon, name, aid in agents_info:
            is_active = active == aid and st.session_state.is_processing
            sc = "active" if is_active else "idle"
            st.markdown(f"""
            <div class="agent-status {sc}">
                <div class="status-dot {sc}"></div>
                {icon} {name}
            </div>
            """, unsafe_allow_html=True)

        st.markdown('<hr class="gradient-divider">', unsafe_allow_html=True)

        # Settings
        st.markdown("### ⚙️ Settings")
        st.session_state.use_reflection = st.toggle("🔍 Self-Reflection", value=st.session_state.use_reflection)
        st.session_state.show_agent_flow = st.toggle("🔄 Show Agent Flow", value=st.session_state.show_agent_flow)

        st.markdown('<hr class="gradient-divider">', unsafe_allow_html=True)

        # KB Stats
        st.markdown("### 📊 Knowledge Base")
        if st.session_state.rag_ready:
            st.markdown("""<div class="success-banner">✅ 22+ documents loaded</div>""", unsafe_allow_html=True)
            for icon, domain, count in [("🏛️","Universities","5"),("📚","Courses","5"),("🏆","Scholarships","4"),("💼","Careers","4"),("🗺️","IT Roadmaps","4")]:
                st.markdown(f"""<div style="display:flex;justify-content:space-between;padding:0.3rem 0;color:rgba(255,255,255,0.6);font-size:0.78rem;border-bottom:1px solid rgba(255,255,255,0.04);"><span>{icon} {domain}</span><span style="color:#667eea;">{count}</span></div>""", unsafe_allow_html=True)

        st.markdown('<hr class="gradient-divider">', unsafe_allow_html=True)

        if st.button("🗑️ Clear Chat", use_container_width=True):
            st.session_state.messages = []
            st.session_state.total_queries = 0
            st.session_state.message_flow = []
            if st.session_state.orchestrator:
                st.session_state.orchestrator.clear_message_log()
            st.rerun()

        st.markdown(f"""<div style="text-align:center;margin-top:1rem;color:rgba(255,255,255,0.2);font-size:0.65rem;">EduMentor AI v1.0.0<br>© 2025 Sharadha Pathirana</div>""", unsafe_allow_html=True)


# ============================================================
# PROCESS QUERY
# ============================================================
def process_user_query(query, orchestrator):
    st.session_state.active_agent = "orchestrator"
    st.session_state.is_processing = True
    try:
        history = [{"role": m["role"], "content": m["content"]} for m in st.session_state.messages[-10:]]
        return orchestrator.process_query(
            query=query, session_id=st.session_state.session_id,
            conversation_history=history, use_reflection=st.session_state.use_reflection
        )
    finally:
        st.session_state.is_processing = False
        st.session_state.active_agent = "idle"


# ============================================================
# MAIN
# ============================================================
def main():
    init_session_state()
    render_sidebar()
    render_hero_header()
    render_stats()
    st.markdown('<hr class="gradient-divider">', unsafe_allow_html=True)

    if st.session_state.orchestrator is None:
        with st.spinner("🚀 Initializing EduMentor AI..."):
            orch, status = initialize_rag_system()
            if status == "success":
                st.session_state.orchestrator = orch
                st.session_state.rag_ready = True
            elif status == "empty":
                st.error("📚 Run: python knowledge_base/ingest_documents.py")
                st.stop()
            else:
                st.error(f"⚠️ Error: {status}")
                st.stop()

    orchestrator = st.session_state.orchestrator

    # Handle pending query
    if hasattr(st.session_state, "pending_query"):
        pending = st.session_state.pending_query
        del st.session_state.pending_query
        if pending and st.session_state.api_configured:
            st.session_state.messages.append({"role": "user", "content": pending, "time": format_timestamp()})
            with st.spinner("🤖 Thinking..."):
                result = process_user_query(pending, orchestrator)
            if result.get("success"):
                st.session_state.messages.append({
                    "role": "assistant", "content": result["response"], "time": format_timestamp(),
                    "agent": result.get("agent_used", ""), "intent": result.get("intent", "")
                })
                st.session_state.total_queries += 1
                st.session_state.message_flow = result.get("message_flow", [])
            st.rerun()

    # Layout
    main_col, side_col = st.columns([3, 1])

    with main_col:
        if not st.session_state.messages:
            render_welcome_screen()
        else:
            render_chat_messages()
            if st.session_state.show_agent_flow and st.session_state.message_flow:
                render_agent_flow(st.session_state.message_flow)

        st.markdown('<hr class="gradient-divider">', unsafe_allow_html=True)

        with st.form(key="chat_form", clear_on_submit=True):
            ic, bc = st.columns([5, 1])
            with ic:
                user_input = st.text_input("Message", placeholder="Ask about universities, careers, scholarships...", label_visibility="collapsed")
            with bc:
                submit = st.form_submit_button("Send 🚀", use_container_width=True)

        if submit and user_input:
            if not st.session_state.api_configured:
                st.error("⚠️ Add Groq API key in sidebar or .env file!")
            else:
                st.session_state.messages.append({"role": "user", "content": user_input, "time": format_timestamp()})
                with st.spinner("🤖 Thinking..."):
                    result = process_user_query(user_input, orchestrator)
                st.session_state.messages.append({
                    "role": "assistant", "content": result.get("response", ""),
                    "time": format_timestamp(), "agent": result.get("agent_used", ""),
                    "intent": result.get("intent", "")
                })
                st.session_state.total_queries += 1
                st.session_state.message_flow = result.get("message_flow", [])
                st.rerun()

    with side_col:
        st.markdown("### 💡 Quick Tips")
        for icon, title, desc in [("🎓","University","Z-scores, admission, fees"),("💼","Career","Salaries, companies"),("🏆","Scholarships","Mahapola, Chevening"),("🗺️","Roadmaps","Web, AI, Cloud")]:
            st.markdown(f"""
            <div class="topic-card" style="margin-bottom:0.6rem;">
                <span class="topic-emoji">{icon}</span>
                <div class="topic-title">{title}</div>
                <div class="topic-desc">{desc}</div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown('<hr class="gradient-divider">', unsafe_allow_html=True)
    render_footer()


if __name__ == "__main__":
    main()