"""
EduMentor AI - RAG Retriever
Main retrieval interface combining search + context building

Pattern Used: ReAct Pattern
- Retriever reasons about what to search
- Acts by querying vector store
- Observes retrieved results
- Reasons about relevance
"""

from typing import List, Dict, Any, Optional, Tuple
from rag.vector_store import VectorStoreManager
from rag.embeddings import EmbeddingManager


class RAGRetriever:
    """
    Main RAG retrieval system.
    
    Implements ReAct pattern:
    1. Reason: Analyze query to determine search strategy
    2. Act: Execute similarity search
    3. Observe: Evaluate retrieved documents
    4. Reason: Build final context from results
    """

    # Domain keywords for smart routing
    DOMAIN_KEYWORDS = {
        "universities": [
            "university", "college", "institution", "campus",
            "colombo", "moratuwa", "peradeniya", "sliit", "nsbm", 
            "kelaniya", "jayewardenepura", "ruhuna", "jaffna",
            "iit", "faculty", "department", "admission", "z-score",
            "ugc", "government university"
        ],
        "courses": [
            "course", "degree", "program", "curriculum", "subject",
            "computer science", "software engineering", "data science",
            "cybersecurity", "artificial intelligence", "machine learning",
            "information technology", "it degree", "cs degree",
            "bsc", "bachelor", "undergraduate", "study"
        ],
        "scholarships": [
            "scholarship", "bursary", "mahapola", "financial aid",
            "funding", "grant", "fee waiver", "stipend", "allowance",
            "chevening", "mext", "australia awards", "japan scholarship",
            "free education", "financial support", "money", "afford"
        ],
        "careers": [
            "career", "job", "salary", "work", "employment",
            "software developer", "data scientist", "project manager",
            "cybersecurity analyst", "engineer", "hire", "company",
            "wso2", "virtusa", "ifs", "dialog", "remote work",
            "income", "earning", "pay", "profession"
        ],
        "it_paths": [
            "roadmap", "path", "how to learn", "get started",
            "beginner", "learn programming", "web development",
            "mobile development", "cloud computing", "devops",
            "flutter", "react", "python", "java", "aws",
            "certification", "skills", "portfolio", "github"
        ]
    }

    def __init__(
        self,
        vector_store: Optional[VectorStoreManager] = None,
        top_k: int = 5,
        similarity_threshold: float = 0.25
    ):
        self.embedding_manager = EmbeddingManager()
        self.vector_store = vector_store or VectorStoreManager(
            embedding_manager=self.embedding_manager
        )
        self.top_k = top_k
        self.similarity_threshold = similarity_threshold

    def retrieve(
        self,
        query: str,
        top_k: Optional[int] = None,
        domain_hint: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Main retrieval method.
        
        ReAct Pattern Implementation:
        - Reason: Detect domain from query
        - Act: Search relevant domain
        - Observe: Check result quality
        - Reason: Format context
        
        Args:
            query: User's question
            top_k: Override default top-k
            domain_hint: Optional domain override
            
        Returns:
            Dictionary with context, sources, and metadata
        """
        k = top_k or self.top_k

        # REASON: Detect domain from query
        detected_domain = domain_hint or self._detect_domain(query)

        # ACT: Primary search in detected domain
        primary_results = self.vector_store.similarity_search(
            query=query,
            top_k=k,
            domain_filter=detected_domain if detected_domain else None,
            similarity_threshold=self.similarity_threshold
        )

        # OBSERVE: If not enough results, search globally
        all_results = primary_results
        if len(primary_results) < 3:
            global_results = self.vector_store.similarity_search(
                query=query,
                top_k=k,
                domain_filter=None,
                similarity_threshold=self.similarity_threshold
            )
            # Merge without duplicates
            seen_contents = {r["content"] for r in primary_results}
            for result in global_results:
                if result["content"] not in seen_contents:
                    all_results.append(result)
                    seen_contents.add(result["content"])

        # Sort by similarity
        all_results.sort(
            key=lambda x: x["similarity_score"],
            reverse=True
        )

        # Take top-k
        final_results = all_results[:k]

        # REASON: Build context string
        context = self._build_context(final_results)

        # Build sources list
        sources = self._extract_sources(final_results)

        return {
            "context": context,
            "sources": sources,
            "num_retrieved": len(final_results),
            "detected_domain": detected_domain,
            "avg_similarity": (
                sum(r["similarity_score"] for r in final_results) / 
                len(final_results)
                if final_results else 0
            ),
            "retrieved_docs": final_results
        }

    def retrieve_with_scores(
        self,
        query: str,
        top_k: int = 10
    ) -> List[Tuple[str, float]]:
        """
        Retrieve documents with their similarity scores.
        Used for evaluation.
        
        Returns:
            List of (content, score) tuples
        """
        results = self.vector_store.similarity_search(
            query=query,
            top_k=top_k,
            similarity_threshold=0.0  # Get all for evaluation
        )

        return [
            (r["content"], r["similarity_score"])
            for r in results
        ]

    def _detect_domain(self, query: str) -> Optional[str]:
        """
        Detect the most relevant domain for a query.
        
        Args:
            query: User's question
            
        Returns:
            Domain name or None for global search
        """
        query_lower = query.lower()
        
        domain_scores = {}
        for domain, keywords in self.DOMAIN_KEYWORDS.items():
            score = sum(
                1 for keyword in keywords 
                if keyword in query_lower
            )
            if score > 0:
                domain_scores[domain] = score

        if not domain_scores:
            return None  # Search globally

        # Return domain with highest keyword match
        return max(domain_scores, key=domain_scores.get)

    def _build_context(self, results: List[Dict[str, Any]]) -> str:
        """
        Build a formatted context string from retrieved documents.
        
        Args:
            results: List of retrieved document dicts
            
        Returns:
            Formatted context string for LLM
        """
        if not results:
            return (
                "No specific information found in the knowledge base. "
                "Please answer based on general knowledge about "
                "Sri Lankan education and IT careers."
            )

        context_parts = []
        context_parts.append(
            "RETRIEVED KNOWLEDGE BASE INFORMATION:\n"
            "=" * 50
        )

        for i, result in enumerate(results, 1):
            domain = result.get("domain", "general")
            source = result.get("source", "unknown")
            score = result.get("similarity_score", 0)
            content = result.get("content", "")

            context_parts.append(
                f"\n[Source {i}: {domain}/{source} "
                f"(Relevance: {score:.2%})]\n"
                f"{content}\n"
                f"{'-' * 40}"
            )

        return "\n".join(context_parts)

    def _extract_sources(
        self, 
        results: List[Dict[str, Any]]
    ) -> List[Dict[str, str]]:
        """
        Extract unique source information from results.
        
        Args:
            results: List of retrieved document dicts
            
        Returns:
            List of source dictionaries
        """
        seen_sources = set()
        sources = []

        for result in results:
            source_key = (
                result.get("domain", ""),
                result.get("source", "")
            )

            if source_key not in seen_sources:
                seen_sources.add(source_key)
                sources.append({
                    "domain": result.get("domain", "unknown"),
                    "filename": result.get("source", "unknown"),
                    "similarity": f"{result.get('similarity_score', 0):.2%}"
                })

        return sources