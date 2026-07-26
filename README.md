# 🎓 EduMentor AI

### Intelligent Education Advisory System for Sri Lankan Students

EduMentor AI is a multi-agent AI application built to help Sri Lankan students make better decisions about **universities, degree programs, scholarships, IT career paths, and learning roadmaps**.  
This project combines **Agentic AI patterns**, **agent-to-agent communication**, **multi-model orchestration**, and a **Retrieval-Augmented Generation (RAG)** pipeline over a domain-specific education knowledge base.

---

## 🔗 Live Demo

**Streamlit App:** https://edumentorai1.streamlit.app

## 🔗 GitHub Repository

**GitHub:** https://github.com/dinithii768/EduMentorAI

---

## 📌 Project Type

**Option A – Real-world problem**

This system addresses a genuine Sri Lankan education problem:

> Students often struggle to compare universities, understand admission requirements, find scholarship opportunities, and plan IT careers using reliable, structured information.

EduMentor AI solves this by providing a domain-grounded advisory assistant using a multi-agent system.

---

## 🎯 Project Goals

EduMentor AI helps students with:

- University information and admission guidance
- Course and degree selection
- Scholarship and financial aid guidance
- IT career planning
- Learning roadmaps for web, AI/ML, cloud, and mobile development
- Comparison of study options in Sri Lanka

---

## 🏗️ System Architecture

```mermaid
flowchart TD
    U[User] --> UI[Streamlit UI]

    UI --> O[Orchestrator Agent]

    O --> R[Router Logic]
    R --> RA[RAG Agent]
    R --> CA[Career Agent]
    R --> AA[Admission Agent]

    RA --> RET[RAG Retriever]
    AA --> RET
    CA --> RET

    RET --> VS[ChromaDB Vector Store]
    VS --> EM[Embeddings: all-MiniLM-L6-v2]
    VS --> KB[Knowledge Base: 22+ Docs]

    RA --> REF[Reflection Agent]
    CA --> REF
    AA --> REF

    REF --> UI

    🤖 Agentic AI Design Patterns Used
This system implements more than 3 required agentic patterns.

1. ReAct Pattern
Used in:

agents/rag_agent.py
agents/admission_agent.py
rag/retriever.py
How it is used:

The agent reasons about the query
Acts by retrieving documents from the vector store
Observes retrieval quality
Synthesizes a response based on retrieved context
2. Planning / Task-Decomposition Pattern
Used in:

agents/career_agent.py
How it is used:

Career-related queries are broken into sub-tasks such as:
salary analysis
skill roadmap
job market analysis
certifications
remote opportunities
3. Reflection / Self-Critique Pattern
Used in:

agents/reflection_agent.py
How it is used:

Generated answers are reviewed before final delivery
The reflection agent improves clarity, completeness, and Sri Lanka-specific usefulness
4. Router Pattern
Used in:

agents/orchestrator.py
utils/model_router.py
How it is used:

Queries are classified by intent
The orchestrator sends them to the correct specialist agent
5. Orchestrator–Worker Pattern
Used in:

agents/orchestrator.py
How it is used:

The orchestrator coordinates all worker agents
It manages routing, execution, reflection, and final response generation
6. Tool-Use Pattern
Used in:

agents/rag_agent.py
rag/retriever.py
rag/vector_store.py
How it is used:

Agents use the vector store and retriever as tools
Retrieval results are passed into the reasoning pipeline
📡 Agent-to-Agent Communication
The system uses structured messages via a custom A2A protocol.

Message Protocol
Defined in:

utils/message_protocol.py
Main structure:

AgentMessage
MessageType
AgentRole
MessageLog
This ensures each agent exchanges structured information such as:

sender
receiver
content
payload
metadata
message type

🔄 Agent Communication Sequence Diagram
sequenceDiagram
    participant User
    participant UI as Streamlit UI
    participant Orch as Orchestrator
    participant Router as Router
    participant Agent as Specialist Agent
    participant Reflect as Reflection Agent

    User->>UI: Ask question
    UI->>Orch: User query
    Orch->>Router: Detect intent
    Router-->>Orch: Intent decision
    Orch->>Agent: Execute specialist task
    Agent-->>Orch: Draft response + sources
    Orch->>Reflect: Review response
    Reflect-->>Orch: Improved response
    Orch-->>UI: Final answer
    UI-->>User: Display response

   🧠 Agents in the System
1. Orchestrator Agent
File: agents/orchestrator.py
Responsible for:

routing
coordinating specialist agents
managing reflection
returning final output
2. RAG Agent
File: agents/rag_agent.py
Responsible for:

retrieval-grounded answers from the knowledge base
3. Career Agent
File: agents/career_agent.py
Responsible for:

career guidance
IT job planning
salaries and learning paths
4. Admission Agent
File: agents/admission_agent.py
Responsible for:

university admissions
courses
Z-scores
entry requirements
5. Reflection Agent
File: agents/reflection_agent.py
Responsible for:

self-critique
improving final answer quality
🧪 Model Selection Strategy
This project deliberately uses different models for different sub-tasks rather than one model for everything.

Sub-task	Model	Provider	Latency	Cost	Context	Reasoning Quality	Why Chosen
Intent routing	Llama 3.1 8B Instant	Groq	Very low	Very low / free-tier friendly	Large	Good for classification	Fast and cheap for routing decisions
RAG answer synthesis	Llama 3.1 8B Instant	Groq	Very low	Very low	Large	Good	Enough quality for retrieval-grounded answers
Career planning	Llama 3.3 70B Versatile	Groq	Moderate	Low	Large	High	Better for deeper reasoning and structured planning
Admission guidance	Llama 3.3 70B Versatile	Groq	Moderate	Low	Large	High	More reliable for education/admission advice
Reflection / critique	Llama 3.3 70B Versatile	Groq	Moderate	Low	Large	High	Stronger model improves self-critique quality
Embeddings	all-MiniLM-L6-v2	Local	Fast	Free	256 token input	N/A	Lightweight, free, effective for semantic search
Model Selection Justification
Groq was selected because of its very low latency and good free-tier usability.
8B model is used where speed matters more than deep reasoning.
70B model is used where answer quality and structured reasoning matter more.
MiniLM embeddings are free, lightweight, and good enough for this domain-specific RAG system.
📚 RAG Pipeline
Knowledge Base
The system uses a domain-specific knowledge base containing 22+ text documents across these categories:

Universities
Courses
Scholarships
Careers
IT Roadmaps
Example document groups
University of Colombo
University of Moratuwa
University of Peradeniya
SLIIT
NSBM
Mahapola Scholarship
Bursary Scheme
International Scholarships
Software Developer Career
Data Scientist Career
AI/ML Roadmap
Web Development Roadmap
🔍 RAG Technical Design
Document Loader
File: rag/document_loader.py

Chunking Strategy
Chunk size: 512
Chunk overlap: 64
Method: paragraph-aware splitting
Why this chunking strategy?
512 tokens provides enough context for education-related facts
64 overlap helps preserve context across chunk boundaries
Paragraph-aware chunking improves readability and retrieval quality
Embedding Model
File: rag/embeddings.py

Model: all-MiniLM-L6-v2
Dimensions: 384
Why chosen: fast, local, free, strong semantic retrieval performance
Vector Store
File: rag/vector_store.py

Vector DB: ChromaDB
Similarity: cosine similarity
Persistence: local persistent storage
Retriever
File: rag/retriever.py

The retriever:

detects likely domain
searches the vector store
retrieves top-k chunks
builds context for the language model
📊 Retrieval Evaluation
A short retrieval evaluation was conducted using 5 sample queries.

Query	Expected Domain	Retrieval Relevance	Comment
What are the admission requirements for Computer Science at University of Moratuwa?	Universities	High	Retrieved Moratuwa-related admission and CS information correctly
How do I apply for the Mahapola scholarship?	Scholarships	High	Retrieved scholarship process and document requirements
What is the salary of a software developer in Sri Lanka?	Careers	High	Retrieved salary ranges and software career details
How do I start learning machine learning from scratch?	IT Roadmaps	Good	Retrieved AI/ML roadmap and beginner learning path
What international scholarships are available for Sri Lankan IT students?	Scholarships	Good	Retrieved international scholarship information relevant to Sri Lankan students
Evaluation Summary
Most retrieval results were relevant and domain-appropriate.
Domain routing performed well for scholarship, career, and university queries.
Some cross-domain overlap exists between courses, careers, and IT roadmaps, but responses remained useful.
📁 Project Structure
text

EduMentorAI/
│
├── agents/
│   ├── orchestrator.py
│   ├── rag_agent.py
│   ├── career_agent.py
│   ├── admission_agent.py
│   └── reflection_agent.py
│
├── rag/
│   ├── document_loader.py
│   ├── embeddings.py
│   ├── vector_store.py
│   ├── retriever.py
│   └── evaluator.py
│
├── utils/
│   ├── message_protocol.py
│   ├── model_router.py
│   ├── helpers.py
│   └── animations.py
│
├── knowledge_base/
│   ├── universities/
│   ├── courses/
│   ├── scholarships/
│   ├── careers/
│   └── it_paths/
│
├── .streamlit/
│   ├── config.toml
│   └── secrets.toml
│
├── app.py
├── config.py
├── requirements.txt
├── packages.txt
└── README.md
⚙️ Setup Instructions
1. Clone the Repository
Bash

git clone https://github.com/dinithii768/EduMentorAI.git
cd EduMentorAI
2. Create Virtual Environment
Bash

py -3.11 -m venv venv311
venv311\Scripts\activate
3. Install Dependencies
Bash

pip install -r requirements.txt
4. Add API Keys
Create a .env file:

env

GROQ_API_KEY=your_groq_key_here
OPENROUTER_API_KEY=your_openrouter_key_here
5. Ingest Knowledge Base (Local)
Bash

python knowledge_base/ingest_documents.py
6. Run the App
Bash

streamlit run app.py
🚀 Deployment
This app is deployed on Streamlit Community Cloud:

Live URL: https://edumentorai1.streamlit.app

Deployment Notes
API keys are handled securely via secrets/environment variables
.env is not committed
.streamlit/secrets.toml is gitignored
venv311/ and chroma_db/ are excluded from source control
🔐 Secrets Management
Sensitive keys are handled using:

.env for local development
Streamlit secrets for deployment
Secrets are never committed to GitHub.

Protected via:

.gitignore
🧪 Example Questions
You can ask questions like:

What are the admission requirements for Computer Science at University of Moratuwa?
Compare SLIIT and NSBM for Software Engineering
How do I apply for the Mahapola scholarship?
What is the salary of a software developer in Sri Lanka?
Give me a roadmap to become a data scientist
What international scholarships are available for Sri Lankan students?
⚠️ Known Limitations
The knowledge base is static and does not automatically update from university websites
Scholarship and admission details may change over time, so official sources should still be checked
ChromaDB may display deprecated configuration warnings locally, but the application still runs correctly
Free-tier cloud environments may sometimes experience temporary throttling
Some highly specific user questions may require more updated external data than the current knowledge base provides
✅ Learning Outcomes Addressed
This project demonstrates:

Applied use of multiple Agentic AI design patterns
Agent-to-agent communication using structured messages
Deliberate multi-model selection
A working RAG pipeline
A deployed public Streamlit application
Practical GitHub-based software engineering workflow
👨‍💻 Developer
Sharadha Pathirana
Horizon Campus
AI / Software Project Submission

📜 License
This project was developed for academic use as part of an Agentic AI module/project.

 
