"""
EduMentor AI - Embedding Manager
Handles text embedding using sentence-transformers

Embedding Model: all-MiniLM-L6-v2
Why chosen:
- Free, runs locally (no API cost)
- 384-dimensional embeddings (good quality/speed balance)
- Excellent semantic similarity for English educational text
- 256 max sequence length (fits our chunk size)
- Widely used, well-tested for RAG applications
"""

from typing import List, Union
import numpy as np


class EmbeddingManager:
    """
    Manages text embeddings for the RAG pipeline.
    
    Model: sentence-transformers/all-MiniLM-L6-v2
    Dimensions: 384
    Max Tokens: 256
    Speed: ~14,200 sentences/sec on CPU
    Size: 80MB (lightweight)
    """

    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        self.model_name = model_name
        self.model = None
        self._load_model()

    def _load_model(self):
        """Load the sentence transformer model."""
        try:
            from sentence_transformers import SentenceTransformer
            print(f"📥 Loading embedding model: {self.model_name}")
            self.model = SentenceTransformer(self.model_name)
            print(f"✅ Embedding model loaded successfully")
        except ImportError:
            raise ImportError(
                "sentence-transformers not installed. "
                "Run: pip install sentence-transformers"
            )
        except Exception as e:
            raise RuntimeError(f"Failed to load embedding model: {e}")

    def embed_text(self, text: str) -> List[float]:
        """
        Embed a single text string.
        
        Args:
            text: Input text to embed
            
        Returns:
            List of floats representing the embedding vector
        """
        if not self.model:
            raise RuntimeError("Embedding model not loaded")
        
        # Clean and prepare text
        text = self._preprocess_text(text)
        
        # Generate embedding
        embedding = self.model.encode(
            text,
            normalize_embeddings=True,  # L2 normalize for cosine similarity
            show_progress_bar=False
        )
        
        return embedding.tolist()

    def embed_batch(
        self, 
        texts: List[str], 
        batch_size: int = 32,
        show_progress: bool = True
    ) -> List[List[float]]:
        """
        Embed multiple texts efficiently in batches.
        
        Args:
            texts: List of texts to embed
            batch_size: Number of texts per batch
            show_progress: Show progress bar
            
        Returns:
            List of embedding vectors
        """
        if not self.model:
            raise RuntimeError("Embedding model not loaded")
        
        # Preprocess all texts
        processed_texts = [self._preprocess_text(t) for t in texts]
        
        # Generate embeddings in batches
        embeddings = self.model.encode(
            processed_texts,
            batch_size=batch_size,
            normalize_embeddings=True,
            show_progress_bar=show_progress,
            convert_to_numpy=True
        )
        
        return embeddings.tolist()

    def embed_query(self, query: str) -> List[float]:
        """
        Embed a search query.
        Adds query prefix for better retrieval performance.
        
        Args:
            query: User's search query
            
        Returns:
            Embedding vector for the query
        """
        # Add query prefix for asymmetric semantic search
        prefixed_query = f"query: {query}"
        return self.embed_text(prefixed_query)

    def compute_similarity(
        self, 
        embedding1: List[float], 
        embedding2: List[float]
    ) -> float:
        """
        Compute cosine similarity between two embeddings.
        
        Args:
            embedding1: First embedding vector
            embedding2: Second embedding vector
            
        Returns:
            Cosine similarity score (0-1, higher is more similar)
        """
        vec1 = np.array(embedding1)
        vec2 = np.array(embedding2)
        
        # Cosine similarity
        similarity = np.dot(vec1, vec2) / (
            np.linalg.norm(vec1) * np.linalg.norm(vec2)
        )
        
        return float(similarity)

    def _preprocess_text(self, text: str) -> str:
        """
        Clean and preprocess text before embedding.
        
        Args:
            text: Raw input text
            
        Returns:
            Cleaned text
        """
        if not text:
            return ""
        
        # Remove excessive whitespace
        text = " ".join(text.split())
        
        # Truncate if too long (model limit is 256 tokens ~ 200 words)
        words = text.split()
        if len(words) > 200:
            text = " ".join(words[:200])
        
        return text.strip()

    def get_model_info(self) -> dict:
        """Return information about the embedding model."""
        return {
            "model_name": self.model_name,
            "embedding_dimensions": 384,
            "max_sequence_length": 256,
            "normalize": True,
            "similarity_metric": "cosine"
        }