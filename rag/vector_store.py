"""
EduMentor AI - Vector Store Manager
Manages ChromaDB vector store for document storage and retrieval

Vector Store: ChromaDB 0.4.24 (NumPy 1.x compatible)
Why ChromaDB:
- Free and open source
- Runs locally (no cloud cost)
- Persistent storage
- Fast similarity search
- Easy Python integration
"""

import os
from typing import List, Dict, Any, Optional
from rag.document_loader import Document
from rag.embeddings import EmbeddingManager


class VectorStoreManager:
    """
    Manages the ChromaDB vector store.

    Storage: Local persistent ChromaDB 0.4.24
    Collection: edumentor_kb
    Similarity: Cosine distance
    """

    def __init__(
        self,
        persist_directory: str = "./chroma_db",
        collection_name: str = "edumentor_kb",
        embedding_manager: Optional[EmbeddingManager] = None
    ):
        self.persist_directory = persist_directory
        self.collection_name = collection_name
        self.embedding_manager = (
            embedding_manager or EmbeddingManager()
        )
        self.client = None
        self.collection = None
        self._initialize_store()

    def _initialize_store(self):
        """Initialize ChromaDB client and collection."""
        try:
            import chromadb
            from chromadb.config import Settings

            print(
                f"🗄️ Initializing ChromaDB at: "
                f"{self.persist_directory}"
            )

            # ChromaDB 0.4.x API - PersistentClient
            self.client = chromadb.Client(
                Settings(
                    chroma_db_impl="duckdb+parquet",
                    persist_directory=self.persist_directory,
                    anonymized_telemetry=False
                )
            )

            # Get or create collection with cosine similarity
            self.collection = (
                self.client.get_or_create_collection(
                    name=self.collection_name,
                    metadata={"hnsw:space": "cosine"}
                )
            )

            count = self.collection.count()
            print(
                f"✅ ChromaDB initialized. "
                f"Documents in store: {count}"
            )

        except Exception as e:
            print(f"❌ ChromaDB error: {e}")
            print("🔄 Trying alternative initialization...")
            self._initialize_store_v2()

    def _initialize_store_v2(self):
        """Alternative initialization for newer ChromaDB."""
        try:
            import chromadb

            os.makedirs(self.persist_directory, exist_ok=True)

            # Try newer API
            self.client = chromadb.PersistentClient(
                path=self.persist_directory
            )

            self.collection = (
                self.client.get_or_create_collection(
                    name=self.collection_name,
                    metadata={"hnsw:space": "cosine"}
                )
            )

            count = self.collection.count()
            print(
                f"✅ ChromaDB v2 initialized. "
                f"Documents: {count}"
            )

        except Exception as e2:
            raise RuntimeError(
                f"ChromaDB initialization failed: {e2}\n"
                f"Run: pip install chromadb==0.4.24 numpy==1.26.4"
            )

    def add_documents(
        self,
        documents: List[Document],
        batch_size: int = 50,
        show_progress: bool = True
    ) -> int:
        """
        Add documents to the vector store.

        Args:
            documents: List of Document objects
            batch_size: Documents per batch
            show_progress: Show progress bar

        Returns:
            Number of documents added
        """
        if not documents:
            print("⚠️ No documents to add")
            return 0

        print(
            f"📤 Adding {len(documents)} "
            f"documents to vector store..."
        )

        added_count = 0

        for i in range(0, len(documents), batch_size):
            batch = documents[i:i + batch_size]

            ids = []
            contents = []
            metadatas = []

            for doc in batch:
                doc_id = self._ensure_unique_id(doc.doc_id)
                ids.append(doc_id)
                contents.append(doc.content)
                metadatas.append({
                    "domain": str(
                        doc.metadata.get("domain", "general")
                    ),
                    "category": str(
                        doc.metadata.get("category", "general")
                    ),
                    "filename": str(
                        doc.metadata.get("filename", "")
                    ),
                    "chunk_index": int(
                        doc.metadata.get("chunk_index", 0)
                    ),
                    "source": str(
                        doc.metadata.get("source", "")
                    )
                })

            # Generate embeddings
            embeddings = self.embedding_manager.embed_batch(
                contents,
                show_progress=False
            )

            # Add to ChromaDB with error handling
            try:
                self.collection.add(
                    ids=ids,
                    documents=contents,
                    embeddings=embeddings,
                    metadatas=metadatas
                )
                added_count += len(batch)

                if show_progress:
                    progress = min(
                        i + batch_size, len(documents)
                    )
                    pct = 100 * progress // len(documents)
                    print(
                        f"   Progress: {progress}/"
                        f"{len(documents)} ({pct}%)"
                    )

            except Exception as e:
                print(f"⚠️ Batch error, trying one-by-one: {e}")
                for did, content, meta, emb in zip(
                    ids, contents, metadatas, embeddings
                ):
                    try:
                        # Skip if already exists
                        existing = self.collection.get(
                            ids=[did]
                        )
                        if existing and existing["ids"]:
                            added_count += 1
                            continue

                        self.collection.add(
                            ids=[did],
                            documents=[content],
                            embeddings=[emb],
                            metadatas=[meta]
                        )
                        added_count += 1
                    except Exception as inner_e:
                        print(
                            f"   ⚠️ Skip {did}: {inner_e}"
                        )

        # Persist data
        try:
            if hasattr(self.client, "persist"):
                self.client.persist()
        except Exception:
            pass

        print(f"✅ Successfully added {added_count} documents")
        return added_count

    def similarity_search(
        self,
        query: str,
        top_k: int = 5,
        domain_filter: Optional[str] = None,
        similarity_threshold: float = 0.3
    ) -> List[Dict[str, Any]]:
        """
        Search for similar documents.

        Args:
            query: Search query text
            top_k: Number of results
            domain_filter: Optional domain filter
            similarity_threshold: Minimum similarity

        Returns:
            List of relevant document dicts
        """
        if self.collection.count() == 0:
            print("⚠️ Vector store is empty.")
            return []

        # Embed query
        query_embedding = self.embedding_manager.embed_query(query)

        # Build filter
        where_filter = None
        if domain_filter:
            where_filter = {"domain": {"$eq": domain_filter}}

        # Query ChromaDB
        try:
            n_results = min(top_k, self.collection.count())

            if where_filter:
                results = self.collection.query(
                    query_embeddings=[query_embedding],
                    n_results=n_results,
                    where=where_filter,
                    include=["documents", "metadatas", "distances"]
                )
            else:
                results = self.collection.query(
                    query_embeddings=[query_embedding],
                    n_results=n_results,
                    include=["documents", "metadatas", "distances"]
                )

        except Exception as e:
            print(f"⚠️ Search error: {e}")
            # Retry without filter
            try:
                results = self.collection.query(
                    query_embeddings=[query_embedding],
                    n_results=min(top_k, self.collection.count()),
                    include=["documents", "metadatas", "distances"]
                )
            except Exception as e2:
                print(f"❌ Search failed: {e2}")
                return []

        # Process results
        retrieved_docs = []

        if (results and results.get("documents")
                and results["documents"][0]):

            documents = results["documents"][0]
            metadatas = results["metadatas"][0]
            distances = results["distances"][0]

            for doc, meta, dist in zip(
                documents, metadatas, distances
            ):
                # Cosine: similarity = 1 - distance
                similarity = max(0.0, 1.0 - dist)

                if similarity >= similarity_threshold:
                    retrieved_docs.append({
                        "content": doc,
                        "metadata": meta,
                        "similarity_score": round(similarity, 4),
                        "domain": meta.get("domain", "unknown"),
                        "source": meta.get("filename", "unknown")
                    })

        retrieved_docs.sort(
            key=lambda x: x["similarity_score"],
            reverse=True
        )

        return retrieved_docs

    def get_collection_stats(self) -> Dict[str, Any]:
        """Get vector store statistics."""
        try:
            count = self.collection.count()
        except Exception:
            count = 0

        stats = {
            "total_documents": count,
            "collection_name": self.collection_name,
            "persist_directory": self.persist_directory,
            "is_empty": count == 0
        }

        if count > 0:
            try:
                limit = min(count, 500)
                sample = self.collection.get(
                    limit=limit,
                    include=["metadatas"]
                )
                domain_counts = {}
                for meta in sample["metadatas"]:
                    domain = meta.get("domain", "unknown")
                    domain_counts[domain] = (
                        domain_counts.get(domain, 0) + 1
                    )
                stats["domain_distribution"] = domain_counts
            except Exception:
                pass

        return stats

    def clear_collection(self):
        """Clear all documents."""
        try:
            self.client.delete_collection(self.collection_name)
            self.collection = self.client.get_or_create_collection(
                name=self.collection_name,
                metadata={"hnsw:space": "cosine"}
            )
            print("✅ Collection cleared")
        except Exception as e:
            print(f"⚠️ Clear error: {e}")

    def _ensure_unique_id(self, doc_id: str) -> str:
        """Ensure valid ChromaDB document ID."""
        clean_id = "".join(
            c if c.isalnum() or c in "_-" else "_"
            for c in doc_id
        )
        return clean_id[:512]

    def document_exists(self, doc_id: str) -> bool:
        """Check if document exists."""
        try:
            result = self.collection.get(ids=[doc_id])
            return len(result["ids"]) > 0
        except Exception:
            return False