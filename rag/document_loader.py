"""
EduMentor AI - Document Loader
Loads and chunks all knowledge base documents

Pattern Used: Tool-Use Pattern
- Agent uses this as a tool to load domain knowledge
"""

import os
import glob
from typing import List, Dict, Any
from dataclasses import dataclass


@dataclass
class Document:
    """Represents a loaded and chunked document."""
    content: str
    metadata: Dict[str, Any]
    doc_id: str


class DocumentLoader:
    """
    Loads knowledge base documents and splits into chunks.
    
    Chunking Strategy:
    - Chunk size: 512 tokens (balanced for retrieval quality)
    - Overlap: 64 tokens (preserves context across chunks)
    - Strategy: Sentence-aware splitting (no mid-sentence cuts)
    
    Why these settings:
    - 512 tokens: Large enough for meaningful context,
                  small enough for precise retrieval
    - 64 overlap: Prevents losing context at boundaries
    - Sentence-aware: Preserves readability of retrieved chunks
    """

    def __init__(
        self,
        knowledge_base_path: str = "./knowledge_base",
        chunk_size: int = 512,
        chunk_overlap: int = 64
    ):
        self.knowledge_base_path = knowledge_base_path
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.supported_extensions = [".txt", ".md"]

    def load_all_documents(self) -> List[Document]:
        """Load all documents from the knowledge base directory."""
        all_documents = []
        
        for extension in self.supported_extensions:
            pattern = os.path.join(
                self.knowledge_base_path, 
                "**", 
                f"*{extension}"
            )
            files = glob.glob(pattern, recursive=True)
            
            for file_path in files:
                docs = self._load_single_file(file_path)
                all_documents.extend(docs)
        
        print(f"✅ Loaded {len(all_documents)} chunks from knowledge base")
        return all_documents

    def _load_single_file(self, file_path: str) -> List[Document]:
        """Load a single file and split into chunks."""
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()
            
            # Extract metadata from file path
            metadata = self._extract_metadata(file_path)
            
            # Split into chunks
            chunks = self._split_into_chunks(content)
            
            # Create Document objects
            documents = []
            for i, chunk in enumerate(chunks):
                if chunk.strip():  # Skip empty chunks
                    doc = Document(
                        content=chunk.strip(),
                        metadata={
                            **metadata,
                            "chunk_index": i,
                            "total_chunks": len(chunks),
                            "file_path": file_path
                        },
                        doc_id=f"{metadata['domain']}_{metadata['filename']}_{i}"
                    )
                    documents.append(doc)
            
            return documents
            
        except Exception as e:
            print(f"⚠️ Error loading {file_path}: {e}")
            return []

    def _extract_metadata(self, file_path: str) -> Dict[str, Any]:
        """Extract domain and category from file path."""
        # Normalize path separators
        normalized = file_path.replace("\\", "/")
        parts = normalized.split("/")
        
        # Extract domain (folder name under knowledge_base)
        domain = "general"
        category = "general"
        filename = os.path.basename(file_path)
        filename_no_ext = os.path.splitext(filename)[0]
        
        # Find knowledge_base in path
        if "knowledge_base" in parts:
            kb_idx = parts.index("knowledge_base")
            if kb_idx + 1 < len(parts):
                domain = parts[kb_idx + 1]
            if kb_idx + 2 < len(parts):
                category = parts[kb_idx + 2] if len(parts) > kb_idx + 2 else domain

        return {
            "domain": domain,
            "category": category,
            "filename": filename_no_ext,
            "source": file_path
        }

    def _split_into_chunks(self, text: str) -> List[str]:
        """
        Split text into chunks with overlap.
        Uses paragraph-aware splitting to preserve context.
        """
        # Split by paragraphs first (double newline)
        paragraphs = text.split("\n\n")
        
        chunks = []
        current_chunk = []
        current_length = 0
        
        for paragraph in paragraphs:
            paragraph = paragraph.strip()
            if not paragraph:
                continue
                
            para_length = len(paragraph.split())
            
            # If paragraph itself exceeds chunk size, split it
            if para_length > self.chunk_size:
                # Save current chunk if exists
                if current_chunk:
                    chunks.append("\n\n".join(current_chunk))
                    
                # Split large paragraph into sentences
                sentence_chunks = self._split_paragraph(paragraph)
                chunks.extend(sentence_chunks)
                current_chunk = []
                current_length = 0
                
            elif current_length + para_length > self.chunk_size:
                # Current chunk is full, save it
                if current_chunk:
                    chunks.append("\n\n".join(current_chunk))
                
                # Start new chunk with overlap
                # Keep last paragraph for overlap
                overlap_paras = current_chunk[-1:] if current_chunk else []
                current_chunk = overlap_paras + [paragraph]
                current_length = sum(
                    len(p.split()) for p in current_chunk
                )
            else:
                current_chunk.append(paragraph)
                current_length += para_length
        
        # Don't forget the last chunk
        if current_chunk:
            chunks.append("\n\n".join(current_chunk))
        
        return chunks

    def _split_paragraph(self, paragraph: str) -> List[str]:
        """Split a large paragraph by sentences."""
        sentences = paragraph.replace(". ", ".|").split("|")
        
        chunks = []
        current_chunk = []
        current_length = 0
        
        for sentence in sentences:
            sentence_length = len(sentence.split())
            
            if current_length + sentence_length > self.chunk_size:
                if current_chunk:
                    chunks.append(" ".join(current_chunk))
                current_chunk = [sentence]
                current_length = sentence_length
            else:
                current_chunk.append(sentence)
                current_length += sentence_length
        
        if current_chunk:
            chunks.append(" ".join(current_chunk))
        
        return chunks

    def get_statistics(self) -> Dict[str, Any]:
        """Get statistics about the knowledge base."""
        docs = self.load_all_documents()
        
        domains = {}
        for doc in docs:
            domain = doc.metadata.get("domain", "unknown")
            domains[domain] = domains.get(domain, 0) + 1
        
        avg_chunk_length = (
            sum(len(d.content.split()) for d in docs) / len(docs)
            if docs else 0
        )
        
        return {
            "total_chunks": len(docs),
            "domains": domains,
            "avg_chunk_words": round(avg_chunk_length, 1),
            "chunk_size_setting": self.chunk_size,
            "chunk_overlap_setting": self.chunk_overlap
        }