"""
EduMentor AI - RAG Evaluator
Evaluates retrieval quality with 5 sample queries

This file documents retrieval evaluation results.
Run: python rag/evaluator.py
"""

from typing import List, Dict, Any


# ============================================================
# 5 SAMPLE QUERIES FOR RETRIEVAL EVALUATION
# ============================================================
EVALUATION_QUERIES = [
    {
        "id": 1,
        "query": "What are the admission requirements for Computer Science at University of Moratuwa?",
        "expected_domain": "universities",
        "expected_keywords": ["moratuwa", "z-score", "combined mathematics", "admission"],
        "relevance_notes": "Should retrieve Moratuwa university guide with Z-score info"
    },
    {
        "id": 2,
        "query": "How do I apply for the Mahapola scholarship and what documents do I need?",
        "expected_domain": "scholarships",
        "expected_keywords": ["mahapola", "grama niladhari", "income", "application"],
        "relevance_notes": "Should retrieve Mahapola scholarship guide with document list"
    },
    {
        "id": 3,
        "query": "What is the salary of a software developer in Sri Lanka?",
        "expected_domain": "careers",
        "expected_keywords": ["salary", "lkr", "software developer", "junior"],
        "relevance_notes": "Should retrieve software developer career guide with salary info"
    },
    {
        "id": 4,
        "query": "How do I start learning machine learning and AI from scratch?",
        "expected_domain": "it_paths",
        "expected_keywords": ["python", "machine learning", "roadmap", "numpy"],
        "relevance_notes": "Should retrieve AI/ML roadmap document"
    },
    {
        "id": 5,
        "query": "What international scholarships are available for Sri Lankan IT students to study abroad?",
        "expected_domain": "scholarships",
        "expected_keywords": ["chevening", "mext", "australia awards", "international"],
        "relevance_notes": "Should retrieve international scholarships guide"
    }
]


def run_retrieval_evaluation(retriever) -> Dict[str, Any]:
    """
    Run evaluation on 5 sample queries.
    
    Args:
        retriever: RAGRetriever instance
        
    Returns:
        Evaluation results dictionary
    """
    print("\n" + "=" * 60)
    print("🔍 RAG RETRIEVAL EVALUATION - EduMentor AI")
    print("=" * 60)

    results = []

    for query_data in EVALUATION_QUERIES:
        print(f"\n📋 Query {query_data['id']}: {query_data['query']}")
        print(f"   Expected domain: {query_data['expected_domain']}")

        # Run retrieval
        retrieval_result = retriever.retrieve(
            query=query_data["query"],
            top_k=5
        )

        # Evaluate results
        retrieved_docs = retrieval_result.get("retrieved_docs", [])
        avg_similarity = retrieval_result.get("avg_similarity", 0)
        detected_domain = retrieval_result.get("detected_domain", "None")
        num_retrieved = retrieval_result.get("num_retrieved", 0)

        # Check keyword relevance
        keyword_hits = 0
        total_keywords = len(query_data["expected_keywords"])

        if retrieved_docs:
            combined_content = " ".join(
                d["content"].lower() for d in retrieved_docs
            )
            for keyword in query_data["expected_keywords"]:
                if keyword.lower() in combined_content:
                    keyword_hits += 1

        keyword_coverage = (
            keyword_hits / total_keywords if total_keywords > 0 else 0
        )

        # Domain match
        domain_match = (
            detected_domain == query_data["expected_domain"]
        )

        # Relevance assessment
        if avg_similarity >= 0.6 and keyword_coverage >= 0.75:
            relevance = "✅ EXCELLENT"
        elif avg_similarity >= 0.4 and keyword_coverage >= 0.5:
            relevance = "🟡 GOOD"
        elif avg_similarity >= 0.25:
            relevance = "🟠 FAIR"
        else:
            relevance = "❌ POOR"

        result = {
            "query_id": query_data["id"],
            "query": query_data["query"],
            "expected_domain": query_data["expected_domain"],
            "detected_domain": detected_domain,
            "domain_match": domain_match,
            "num_retrieved": num_retrieved,
            "avg_similarity": avg_similarity,
            "keyword_coverage": keyword_coverage,
            "relevance_rating": relevance,
            "top_sources": [
                f"{d['domain']}/{d['source']}"
                for d in retrieved_docs[:3]
            ]
        }

        results.append(result)

        # Print results
        print(f"   Detected domain: {detected_domain} "
              f"({'✅' if domain_match else '❌'})")
        print(f"   Documents retrieved: {num_retrieved}")
        print(f"   Avg similarity: {avg_similarity:.3f}")
        print(f"   Keyword coverage: {keyword_coverage:.1%}")
        print(f"   Overall relevance: {relevance}")
        print(f"   Top sources: {result['top_sources']}")

        if retrieved_docs:
            print(f"\n   📄 Top retrieved chunk preview:")
            preview = retrieved_docs[0]["content"][:200]
            print(f"   '{preview}...'")

        print(f"\n   💭 Assessment: {query_data['relevance_notes']}")
        print("-" * 60)

    # Summary
    print("\n" + "=" * 60)
    print("📊 EVALUATION SUMMARY")
    print("=" * 60)

    excellent = sum(1 for r in results if "EXCELLENT" in r["relevance_rating"])
    good = sum(1 for r in results if "GOOD" in r["relevance_rating"])
    fair = sum(1 for r in results if "FAIR" in r["relevance_rating"])
    poor = sum(1 for r in results if "POOR" in r["relevance_rating"])

    avg_sim_all = sum(r["avg_similarity"] for r in results) / len(results)
    avg_kw = sum(r["keyword_coverage"] for r in results) / len(results)
    domain_accuracy = sum(1 for r in results if r["domain_match"]) / len(results)

    print(f"   Total queries evaluated: {len(results)}")
    print(f"   Excellent: {excellent} | Good: {good} | "
          f"Fair: {fair} | Poor: {poor}")
    print(f"   Average similarity score: {avg_sim_all:.3f}")
    print(f"   Average keyword coverage: {avg_kw:.1%}")
    print(f"   Domain detection accuracy: {domain_accuracy:.1%}")
    print("=" * 60)

    return {
        "total_queries": len(results),
        "excellent": excellent,
        "good": good,
        "fair": fair,
        "poor": poor,
        "avg_similarity": avg_sim_all,
        "avg_keyword_coverage": avg_kw,
        "domain_accuracy": domain_accuracy,
        "detailed_results": results
    }


if __name__ == "__main__":
    """Run standalone evaluation."""
    import sys
    import os
    sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

    from rag.retriever import RAGRetriever
    from rag.vector_store import VectorStoreManager
    from rag.embeddings import EmbeddingManager

    print("Initializing RAG system for evaluation...")
    embedding_manager = EmbeddingManager()
    vector_store = VectorStoreManager(embedding_manager=embedding_manager)
    retriever = RAGRetriever(vector_store=vector_store)

    if vector_store.get_collection_stats()["total_documents"] == 0:
        print("⚠️ Vector store is empty!")
        print("Run: python knowledge_base/ingest_documents.py first")
    else:
        evaluation_results = run_retrieval_evaluation(retriever)
        print("\n✅ Evaluation complete!")