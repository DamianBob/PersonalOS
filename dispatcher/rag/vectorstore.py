"""
ChromaDB Vector Store

Persistent vector storage with multiple collections for different content types.
"""

import chromadb
from chromadb.config import Settings
from pathlib import Path
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
import hashlib
import re


@dataclass
class SearchResult:
    """A single search result from the vector store."""
    id: str
    content: str
    metadata: Dict[str, Any]
    distance: float
    source: str  # Collection name

    @property
    def score(self) -> float:
        """Convert distance to similarity score (higher is better)."""
        # ChromaDB uses L2 distance by default
        return 1.0 / (1.0 + self.distance)


class VectorStore:
    """
    ChromaDB-based vector store with multiple collections.

    Collections:
    - vault_notes: Obsidian vault notes
    - directives: Project directives
    - skills: Claude Code skills
    - documents: User-uploaded documents
    """

    COLLECTIONS = ["vault_notes", "directives", "skills", "documents"]

    def __init__(
        self,
        persist_path: Path,
        embedding_fn: callable
    ):
        """
        Initialize the vector store.

        Args:
            persist_path: Directory for ChromaDB persistence
            embedding_fn: Async function that takes text and returns embedding vector
        """
        self.persist_path = Path(persist_path)
        self.persist_path.mkdir(parents=True, exist_ok=True)
        self.embedding_fn = embedding_fn

        # Initialize ChromaDB with persistence
        self.client = chromadb.PersistentClient(
            path=str(self.persist_path),
            settings=Settings(
                anonymized_telemetry=False,
                allow_reset=True
            )
        )

        # Get or create collections
        self.collections: Dict[str, chromadb.Collection] = {}
        for name in self.COLLECTIONS:
            self.collections[name] = self.client.get_or_create_collection(
                name=name,
                metadata={"hnsw:space": "cosine"}  # Use cosine similarity
            )

    def _generate_id(self, content: str, source_path: str = "") -> str:
        """Generate a deterministic ID for content."""
        combined = f"{source_path}:{content[:200]}"
        return hashlib.sha256(combined.encode()).hexdigest()[:16]

    def _chunk_text(
        self,
        text: str,
        chunk_size: int = 500,
        chunk_overlap: int = 50
    ) -> List[str]:
        """
        Split text into overlapping chunks.

        Args:
            text: Text to chunk
            chunk_size: Target size of each chunk in characters
            chunk_overlap: Overlap between chunks

        Returns:
            List of text chunks
        """
        if not text or len(text) <= chunk_size:
            return [text] if text else []

        chunks = []
        # Split by paragraphs first
        paragraphs = re.split(r'\n\n+', text)

        current_chunk = ""
        for para in paragraphs:
            # If paragraph itself is too long, split by sentences
            if len(para) > chunk_size:
                sentences = re.split(r'(?<=[.!?])\s+', para)
                for sentence in sentences:
                    if len(current_chunk) + len(sentence) <= chunk_size:
                        current_chunk += sentence + " "
                    else:
                        if current_chunk.strip():
                            chunks.append(current_chunk.strip())
                        current_chunk = sentence + " "
            elif len(current_chunk) + len(para) <= chunk_size:
                current_chunk += para + "\n\n"
            else:
                if current_chunk.strip():
                    chunks.append(current_chunk.strip())
                current_chunk = para + "\n\n"

        if current_chunk.strip():
            chunks.append(current_chunk.strip())

        # Add overlap between chunks
        if len(chunks) > 1 and chunk_overlap > 0:
            overlapped_chunks = []
            for i, chunk in enumerate(chunks):
                if i > 0:
                    # Get last N characters from previous chunk
                    prev_overlap = chunks[i - 1][-chunk_overlap:]
                    chunk = prev_overlap + " " + chunk
                overlapped_chunks.append(chunk)
            return overlapped_chunks

        return chunks

    async def add_document(
        self,
        collection_name: str,
        content: str,
        metadata: Dict[str, Any],
        source_path: str = "",
        chunk: bool = True,
        chunk_size: int = 500,
        chunk_overlap: int = 50
    ) -> int:
        """
        Add a document to a collection.

        Args:
            collection_name: Target collection
            content: Document content
            metadata: Metadata to store with the document
            source_path: Path to source file (for ID generation)
            chunk: Whether to chunk the document
            chunk_size: Size of chunks if chunking
            chunk_overlap: Overlap between chunks

        Returns:
            Number of chunks added
        """
        if collection_name not in self.collections:
            raise ValueError(f"Unknown collection: {collection_name}")

        collection = self.collections[collection_name]

        # Chunk if needed
        if chunk:
            chunks = self._chunk_text(content, chunk_size, chunk_overlap)
        else:
            chunks = [content] if content else []

        if not chunks:
            return 0

        # Generate embeddings
        embeddings = []
        for chunk_text in chunks:
            embedding = await self.embedding_fn(chunk_text)
            embeddings.append(embedding)

        # Generate IDs and prepare data
        ids = []
        documents = []
        metadatas = []

        for i, (chunk_text, embedding) in enumerate(zip(chunks, embeddings)):
            chunk_id = f"{self._generate_id(chunk_text, source_path)}_{i}"
            ids.append(chunk_id)
            documents.append(chunk_text)
            metadatas.append({
                **metadata,
                "chunk_index": i,
                "total_chunks": len(chunks),
                "source_path": source_path
            })

        # Add to collection
        collection.add(
            ids=ids,
            embeddings=embeddings,
            documents=documents,
            metadatas=metadatas
        )

        return len(chunks)

    async def search(
        self,
        query: str,
        collections: Optional[List[str]] = None,
        limit: int = 5,
        where: Optional[Dict[str, Any]] = None
    ) -> List[SearchResult]:
        """
        Search across collections.

        Args:
            query: Search query
            collections: Collections to search (None = all)
            limit: Maximum results per collection
            where: Optional metadata filter

        Returns:
            List of SearchResult objects, sorted by relevance
        """
        if collections is None:
            collections = self.COLLECTIONS

        # Generate query embedding
        query_embedding = await self.embedding_fn(query)

        all_results = []

        for collection_name in collections:
            if collection_name not in self.collections:
                continue

            collection = self.collections[collection_name]

            # Query the collection
            results = collection.query(
                query_embeddings=[query_embedding],
                n_results=limit,
                where=where,
                include=["documents", "metadatas", "distances"]
            )

            # Parse results
            if results and results["ids"] and results["ids"][0]:
                for i, doc_id in enumerate(results["ids"][0]):
                    all_results.append(SearchResult(
                        id=doc_id,
                        content=results["documents"][0][i],
                        metadata=results["metadatas"][0][i] if results["metadatas"] else {},
                        distance=results["distances"][0][i] if results["distances"] else 0.0,
                        source=collection_name
                    ))

        # Sort by distance (lower is better for L2/cosine)
        all_results.sort(key=lambda r: r.distance)

        return all_results[:limit]

    async def delete_document(
        self,
        collection_name: str,
        source_path: str
    ) -> int:
        """
        Delete all chunks of a document by source path.

        Args:
            collection_name: Target collection
            source_path: Path to source file

        Returns:
            Number of chunks deleted
        """
        if collection_name not in self.collections:
            return 0

        collection = self.collections[collection_name]

        # Find all chunks with this source path
        results = collection.get(
            where={"source_path": source_path},
            include=["metadatas"]
        )

        if not results["ids"]:
            return 0

        # Delete them
        collection.delete(ids=results["ids"])
        return len(results["ids"])

    def get_collection_stats(self) -> Dict[str, int]:
        """Get document count per collection."""
        stats = {}
        for name, collection in self.collections.items():
            stats[name] = collection.count()
        return stats

    def clear_collection(self, collection_name: str) -> bool:
        """Clear all documents from a collection."""
        if collection_name not in self.collections:
            return False

        # Delete and recreate collection
        self.client.delete_collection(collection_name)
        self.collections[collection_name] = self.client.create_collection(
            name=collection_name,
            metadata={"hnsw:space": "cosine"}
        )
        return True

    def reset_all(self):
        """Clear all collections."""
        for name in self.COLLECTIONS:
            self.clear_collection(name)
