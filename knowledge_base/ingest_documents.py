"""
EduMentor AI - Document Ingestion Script
Run this ONCE to populate the vector store

Usage:
    python knowledge_base/ingest_documents.py
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from rag.document_loader import DocumentLoader
from rag.embeddings import EmbeddingManager
from rag.vector_store import VectorStoreManager


def run_ingestion(force_reingest: bool = False):
    """
    Run the full document ingestion pipeline.
    
    Args:
        force_reingest: Clear existing data and reingest
    """
    print("\n" + "=" * 60)
    print("🚀 EduMentor AI - Document Ingestion Pipeline")
    print("=" * 60)

    # Step 1: Initialize components
    print("\n📋 Step 1: Initializing components...")
    loader = DocumentLoader(
        knowledge_base_path="./knowledge_base",
        chunk_size=512,
        chunk_overlap=64
    )
    embedding_manager = EmbeddingManager(
        model_name="all-MiniLM-L6-v2"
    )
    vector_store = VectorStoreManager(
        persist_directory="./chroma_db",
        collection_name="edumentor_kb",
        embedding_manager=embedding_manager
    )

    # Step 2: Check existing data
    stats = vector_store.get_collection_stats()
    print(f"\n📊 Current vector store: {stats['total_documents']} documents")

    if stats["total_documents"] > 0 and not force_reingest:
        print("✅ Vector store already populated!")
        print("   Use force_reingest=True to reingest")
        print(f"   Domain distribution: {stats.get('domain_distribution', {})}")
        return stats

    # Step 3: Clear if reingesting
    if force_reingest and stats["total_documents"] > 0:
        print("\n🗑️ Clearing existing data for re-ingestion...")
        vector_store.clear_collection()

    # Step 4: Load documents
    print("\n📂 Step 2: Loading knowledge base documents...")
    kb_stats = loader.get_statistics()
    print(f"   Found {kb_stats['total_chunks']} chunks across domains:")
    for domain, count in kb_stats['domains'].items():
        print(f"   - {domain}: {count} chunks")
    print(f"   Average chunk size: {kb_stats['avg_chunk_words']} words")

    documents = loader.load_all_documents()

    if not documents:
        print("❌ No documents found! Check knowledge_base directory")
        return None

    # Step 5: Add to vector store
    print(f"\n💾 Step 3: Adding {len(documents)} chunks to ChromaDB...")
    added = vector_store.add_documents(
        documents=documents,
        batch_size=50,
        show_progress=True
    )

    # Step 6: Verify
    print("\n✅ Step 4: Verifying ingestion...")
    final_stats = vector_store.get_collection_stats()
    print(f"   Total documents in store: {final_stats['total_documents']}")
    print(f"   Domain distribution:")
    for domain, count in final_stats.get("domain_distribution", {}).items():
        print(f"   - {domain}: {count} chunks")

    # Step 7: Quick test search
    print("\n🔍 Step 5: Quick test search...")
    test_results = vector_store.similarity_search(
        query="computer science degree Sri Lanka",
        top_k=3
    )
    print(f"   Test query returned {len(test_results)} results")
    if test_results:
        print(f"   Top result similarity: {test_results[0]['similarity_score']:.3f}")
        print(f"   Top result domain: {test_results[0]['domain']}")
        print(f"   Preview: {test_results[0]['content'][:100]}...")

    print("\n" + "=" * 60)
    print("✅ INGESTION COMPLETE!")
    print("=" * 60)
    print(f"   Documents ingested: {added}")
    print(f"   Vector store location: ./chroma_db")
    print(f"   Collection name: edumentor_kb")
    print("\nNext step: Run the application with: streamlit run app.py")

    return final_stats


if __name__ == "__main__":
    # Check for --force flag
    force = "--force" in sys.argv
    if force:
        print("🔄 Force re-ingestion mode enabled")

    run_ingestion(force_reingest=force)