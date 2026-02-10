"""
RAG Manager

Orchestrates indexing and retrieval across all content sources:
- Vault notes
- Directives
- Skills
- Uploaded documents
"""

import asyncio
from pathlib import Path
from typing import List, Dict, Any, Optional
from datetime import datetime
import logging

from .embeddings import EmbeddingClient
from .vectorstore import VectorStore, SearchResult


logger = logging.getLogger(__name__)


class RAGManager:
    """
    Main RAG orchestration layer.

    Handles:
    - Initial indexing of vault, directives, skills
    - Incremental updates
    - Semantic search across all sources
    """

    def __init__(
        self,
        embedding_client: EmbeddingClient,
        vector_store: VectorStore,
        vault_path: Path,
        directives_path: Path,
        skills_path: Path,
        chunk_size: int = 500,
        chunk_overlap: int = 50
    ):
        """
        Initialize the RAG manager.

        Args:
            embedding_client: Client for generating embeddings
            vector_store: Vector store for persistence
            vault_path: Path to Obsidian vault
            directives_path: Path to directives folder
            skills_path: Path to skills folder
            chunk_size: Default chunk size
            chunk_overlap: Default chunk overlap
        """
        self.embedding_client = embedding_client
        self.vector_store = vector_store
        self.vault_path = Path(vault_path)
        self.directives_path = Path(directives_path)
        self.skills_path = Path(skills_path)
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self._indexed_files: Dict[str, datetime] = {}

    async def _get_embedding(self, text: str) -> List[float]:
        """Get embedding for text using the embedding client."""
        response = await self.embedding_client.embed(text)
        return response.embedding

    async def index_vault(self, force: bool = False) -> Dict[str, int]:
        """
        Index all notes in the vault.

        Args:
            force: If True, reindex all files regardless of modification time

        Returns:
            Dict with counts of indexed files per folder
        """
        stats = {}

        if not self.vault_path.exists():
            logger.warning(f"Vault path does not exist: {self.vault_path}")
            return stats

        # Iterate through vault folders
        for folder in self.vault_path.iterdir():
            if not folder.is_dir() or folder.name.startswith("."):
                continue

            folder_count = 0
            for file_path in folder.glob("**/*.md"):
                try:
                    # Check if file needs indexing
                    file_key = str(file_path)
                    file_mtime = datetime.fromtimestamp(file_path.stat().st_mtime)

                    if not force and file_key in self._indexed_files:
                        if self._indexed_files[file_key] >= file_mtime:
                            continue

                    # Read and index the file
                    content = file_path.read_text(encoding="utf-8")
                    if not content.strip():
                        continue

                    # Extract title from filename
                    title = file_path.stem

                    # Build metadata
                    metadata = {
                        "title": title,
                        "folder": folder.name,
                        "type": "vault_note",
                        "indexed_at": datetime.now().isoformat()
                    }

                    # Delete existing chunks for this file
                    await self.vector_store.delete_document(
                        "vault_notes",
                        str(file_path)
                    )

                    # Add to vector store
                    chunks_added = await self.vector_store.add_document(
                        collection_name="vault_notes",
                        content=content,
                        metadata=metadata,
                        source_path=str(file_path),
                        chunk_size=self.chunk_size,
                        chunk_overlap=self.chunk_overlap
                    )

                    self._indexed_files[file_key] = file_mtime
                    folder_count += 1
                    logger.debug(f"Indexed {file_path.name}: {chunks_added} chunks")

                except Exception as e:
                    logger.error(f"Error indexing {file_path}: {e}")

            if folder_count > 0:
                stats[folder.name] = folder_count

        return stats

    async def index_directives(self, force: bool = False) -> int:
        """
        Index all directives.

        Args:
            force: If True, reindex all files

        Returns:
            Number of directives indexed
        """
        count = 0

        if not self.directives_path.exists():
            logger.warning(f"Directives path does not exist: {self.directives_path}")
            return count

        for file_path in self.directives_path.glob("*.md"):
            try:
                file_key = str(file_path)
                file_mtime = datetime.fromtimestamp(file_path.stat().st_mtime)

                if not force and file_key in self._indexed_files:
                    if self._indexed_files[file_key] >= file_mtime:
                        continue

                content = file_path.read_text(encoding="utf-8")
                if not content.strip():
                    continue

                metadata = {
                    "title": file_path.stem,
                    "type": "directive",
                    "indexed_at": datetime.now().isoformat()
                }

                await self.vector_store.delete_document("directives", str(file_path))
                await self.vector_store.add_document(
                    collection_name="directives",
                    content=content,
                    metadata=metadata,
                    source_path=str(file_path),
                    chunk_size=self.chunk_size,
                    chunk_overlap=self.chunk_overlap
                )

                self._indexed_files[file_key] = file_mtime
                count += 1

            except Exception as e:
                logger.error(f"Error indexing directive {file_path}: {e}")

        return count

    async def index_skills(self, force: bool = False) -> int:
        """
        Index all skills.

        Args:
            force: If True, reindex all files

        Returns:
            Number of skills indexed
        """
        count = 0

        if not self.skills_path.exists():
            logger.warning(f"Skills path does not exist: {self.skills_path}")
            return count

        for skill_dir in self.skills_path.iterdir():
            if not skill_dir.is_dir():
                continue

            skill_file = skill_dir / "SKILL.md"
            if not skill_file.exists():
                continue

            try:
                file_key = str(skill_file)
                file_mtime = datetime.fromtimestamp(skill_file.stat().st_mtime)

                if not force and file_key in self._indexed_files:
                    if self._indexed_files[file_key] >= file_mtime:
                        continue

                content = skill_file.read_text(encoding="utf-8")
                if not content.strip():
                    continue

                metadata = {
                    "title": skill_dir.name,
                    "type": "skill",
                    "indexed_at": datetime.now().isoformat()
                }

                await self.vector_store.delete_document("skills", str(skill_file))
                await self.vector_store.add_document(
                    collection_name="skills",
                    content=content,
                    metadata=metadata,
                    source_path=str(skill_file),
                    chunk_size=self.chunk_size,
                    chunk_overlap=self.chunk_overlap
                )

                self._indexed_files[file_key] = file_mtime
                count += 1

            except Exception as e:
                logger.error(f"Error indexing skill {skill_dir.name}: {e}")

        return count

    async def index_document(
        self,
        file_path: Path,
        metadata: Optional[Dict[str, Any]] = None
    ) -> int:
        """
        Index a single document (for user uploads).

        Args:
            file_path: Path to the document
            metadata: Optional additional metadata

        Returns:
            Number of chunks added
        """
        file_path = Path(file_path)
        if not file_path.exists():
            raise FileNotFoundError(f"Document not found: {file_path}")

        content = file_path.read_text(encoding="utf-8")
        if not content.strip():
            return 0

        doc_metadata = {
            "title": file_path.stem,
            "type": "document",
            "filename": file_path.name,
            "indexed_at": datetime.now().isoformat(),
            **(metadata or {})
        }

        # Delete existing if re-indexing
        await self.vector_store.delete_document("documents", str(file_path))

        return await self.vector_store.add_document(
            collection_name="documents",
            content=content,
            metadata=doc_metadata,
            source_path=str(file_path),
            chunk_size=self.chunk_size,
            chunk_overlap=self.chunk_overlap
        )

    async def search(
        self,
        query: str,
        limit: int = 5,
        collections: Optional[List[str]] = None,
        min_score: float = 0.0
    ) -> List[SearchResult]:
        """
        Semantic search across all indexed content.

        Args:
            query: Search query
            limit: Maximum results
            collections: Specific collections to search (None = all)
            min_score: Minimum similarity score (0-1)

        Returns:
            List of SearchResult objects
        """
        results = await self.vector_store.search(
            query=query,
            collections=collections,
            limit=limit * 2  # Get extra for filtering
        )

        # Filter by minimum score
        if min_score > 0:
            results = [r for r in results if r.score >= min_score]

        return results[:limit]

    async def get_context(
        self,
        query: str,
        max_tokens: int = 2000,
        collections: Optional[List[str]] = None
    ) -> str:
        """
        Get relevant context for a query, formatted for LLM consumption.

        Args:
            query: The query to find context for
            max_tokens: Approximate max tokens in context
            collections: Collections to search

        Returns:
            Formatted context string
        """
        results = await self.search(
            query=query,
            limit=10,
            collections=collections
        )

        if not results:
            return ""

        context_parts = []
        total_chars = 0
        char_limit = max_tokens * 4  # Rough char to token estimate

        for result in results:
            if total_chars >= char_limit:
                break

            # Format each result
            source_info = f"[{result.source}]"
            if "title" in result.metadata:
                source_info += f" {result.metadata['title']}"
            if "folder" in result.metadata:
                source_info += f" ({result.metadata['folder']})"

            part = f"---\n{source_info}\n{result.content}\n"
            context_parts.append(part)
            total_chars += len(part)

        return "\n".join(context_parts)

    async def reindex_all(self) -> Dict[str, Any]:
        """
        Force reindex of all content.

        Returns:
            Stats about what was indexed
        """
        self._indexed_files.clear()

        vault_stats = await self.index_vault(force=True)
        directives_count = await self.index_directives(force=True)
        skills_count = await self.index_skills(force=True)

        return {
            "vault": vault_stats,
            "directives": directives_count,
            "skills": skills_count,
            "total_files": sum(vault_stats.values()) + directives_count + skills_count
        }

    def get_stats(self) -> Dict[str, Any]:
        """Get indexing statistics."""
        collection_stats = self.vector_store.get_collection_stats()
        return {
            "collections": collection_stats,
            "total_chunks": sum(collection_stats.values()),
            "indexed_files": len(self._indexed_files)
        }

    async def initialize(self):
        """
        Initialize RAG by indexing all content.
        Call this on startup.
        """
        logger.info("Initializing RAG index...")

        # Check if embedding model is available
        if not await self.embedding_client.check_model_available():
            logger.warning(
                f"Embedding model '{self.embedding_client.model}' not found. "
                "Run: ollama pull nomic-embed-text"
            )
            return

        # Index everything
        try:
            stats = await self.reindex_all()
            logger.info(f"RAG initialization complete: {stats}")
        except Exception as e:
            logger.error(f"RAG initialization failed: {e}")
            raise
