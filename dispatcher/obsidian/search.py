"""
Vault Search

Full-text search across the Obsidian vault.
"""

import re
from pathlib import Path
from typing import List, Optional
from dataclasses import dataclass

from .vault import VaultManager


@dataclass
class SearchResult:
    """A search result from the vault."""
    filename: str
    folder: str
    snippet: str
    score: float

    @property
    def path(self) -> str:
        """Get the relative path."""
        return f"{self.folder}/{self.filename}"

    @property
    def link(self) -> str:
        """Get Obsidian wiki-link."""
        return f"[[{self.filename.replace('.md', '')}]]"


class VaultSearch:
    """
    Searches across the Obsidian vault.

    Features:
    - Full-text search
    - Folder filtering
    - Relevance scoring
    """

    def __init__(self, vault: VaultManager):
        """
        Initialize vault search.

        Args:
            vault: VaultManager instance
        """
        self.vault = vault

    def search(
        self,
        query: str,
        folders: Optional[List[str]] = None,
        limit: int = 10
    ) -> List[SearchResult]:
        """
        Search the vault for a query.

        Args:
            query: Search query
            folders: Optional list of folders to search
            limit: Maximum results to return

        Returns:
            List of SearchResult objects
        """
        results = []
        query_lower = query.lower()
        query_words = query_lower.split()

        # Determine folders to search
        if folders:
            search_folders = folders
        else:
            search_folders = [
                "Daily",
                "Conversations",
                "Entities",
                "Entities/People",
                "Entities/Companies",
                "Entities/Projects",
                "Learnings",
                "Pending"
            ]

        for folder in search_folders:
            folder_path = self.vault.vault_path / folder
            if not folder_path.exists():
                continue

            for file_path in folder_path.glob("*.md"):
                try:
                    content = file_path.read_text(encoding='utf-8')
                    content_lower = content.lower()

                    # Calculate score based on word matches
                    score = 0
                    for word in query_words:
                        score += content_lower.count(word)

                    if score > 0:
                        # Extract snippet around first match
                        snippet = self._extract_snippet(content, query_words[0])

                        results.append(SearchResult(
                            filename=file_path.name,
                            folder=folder,
                            snippet=snippet,
                            score=score
                        ))
                except Exception:
                    continue

        # Sort by score and limit
        results.sort(key=lambda x: x.score, reverse=True)
        return results[:limit]

    def search_by_tag(self, tag: str) -> List[SearchResult]:
        """
        Search for notes with a specific tag.

        Args:
            tag: Tag to search for (with or without #)

        Returns:
            List of matching notes
        """
        if not tag.startswith("#"):
            tag = f"#{tag}"

        return self.search(tag)

    def search_conversations(
        self,
        query: str,
        limit: int = 5
    ) -> List[SearchResult]:
        """
        Search only in conversations.

        Args:
            query: Search query
            limit: Maximum results

        Returns:
            List of SearchResult objects
        """
        return self.search(query, folders=["Conversations"], limit=limit)

    def search_entities(
        self,
        query: str,
        entity_type: Optional[str] = None,
        limit: int = 10
    ) -> List[SearchResult]:
        """
        Search for entities.

        Args:
            query: Search query
            entity_type: Optional type filter (People, Companies, Projects)
            limit: Maximum results

        Returns:
            List of SearchResult objects
        """
        if entity_type:
            folders = [f"Entities/{entity_type}"]
        else:
            folders = [
                "Entities",
                "Entities/People",
                "Entities/Companies",
                "Entities/Projects"
            ]

        return self.search(query, folders=folders, limit=limit)

    def get_recent_notes(
        self,
        folder: str,
        limit: int = 5
    ) -> List[str]:
        """
        Get most recently modified notes in a folder.

        Args:
            folder: Folder to search
            limit: Maximum results

        Returns:
            List of note filenames
        """
        folder_path = self.vault.vault_path / folder
        if not folder_path.exists():
            return []

        files = list(folder_path.glob("*.md"))
        files.sort(key=lambda x: x.stat().st_mtime, reverse=True)

        return [f.stem for f in files[:limit]]

    def _extract_snippet(
        self,
        content: str,
        query_word: str,
        context_chars: int = 100
    ) -> str:
        """
        Extract a snippet around the first match.

        Args:
            content: Full content
            query_word: Word to find
            context_chars: Characters of context on each side

        Returns:
            Snippet with match highlighted
        """
        content_lower = content.lower()
        pos = content_lower.find(query_word.lower())

        if pos == -1:
            return content[:200] + "..."

        start = max(0, pos - context_chars)
        end = min(len(content), pos + len(query_word) + context_chars)

        snippet = content[start:end]

        # Add ellipsis if truncated
        if start > 0:
            snippet = "..." + snippet
        if end < len(content):
            snippet = snippet + "..."

        return snippet.replace("\n", " ").strip()
