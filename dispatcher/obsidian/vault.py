"""
Obsidian Vault Manager

Handles CRUD operations on the Obsidian vault.
"""

import os
from pathlib import Path
from datetime import datetime
from typing import Optional, List
import logging

logger = logging.getLogger(__name__)


class VaultManager:
    """
    Manages the Obsidian vault structure and file operations.

    Vault structure:
    - Daily/          Daily notes
    - Conversations/  Chat session logs
    - Entities/       People, companies, projects
    - Learnings/      Self-annealing insights
    - Pending/        Tasks and reminders
    - Templates/      Note templates
    """

    FOLDERS = [
        "Daily",
        "Conversations",
        "Entities",
        "Entities/People",
        "Entities/Companies",
        "Entities/Projects",
        "Learnings",
        "Pending",
        "Templates"
    ]

    def __init__(self, vault_path: Path):
        """
        Initialize the vault manager.

        Args:
            vault_path: Path to Obsidian vault root
        """
        self.vault_path = vault_path

    def ensure_structure(self):
        """Create vault folder structure if it doesn't exist."""
        self.vault_path.mkdir(parents=True, exist_ok=True)

        for folder in self.FOLDERS:
            folder_path = self.vault_path / folder
            folder_path.mkdir(parents=True, exist_ok=True)

        logger.info(f"Vault structure ensured at {self.vault_path}")

    def write_note(
        self,
        folder: str,
        filename: str,
        content: str,
        overwrite: bool = False
    ) -> Path:
        """
        Write a note to the vault.

        Args:
            folder: Target folder (e.g., "Daily", "Conversations")
            filename: Note filename (without .md extension)
            content: Note content
            overwrite: Whether to overwrite existing file

        Returns:
            Path to written file

        Raises:
            FileExistsError: If file exists and overwrite=False
        """
        folder_path = self.vault_path / folder
        folder_path.mkdir(parents=True, exist_ok=True)

        # Ensure .md extension
        if not filename.endswith(".md"):
            filename = f"{filename}.md"

        file_path = folder_path / filename

        if file_path.exists() and not overwrite:
            raise FileExistsError(f"Note already exists: {file_path}")

        file_path.write_text(content, encoding='utf-8')
        return file_path

    def append_note(
        self,
        folder: str,
        filename: str,
        content: str,
        create: bool = True
    ) -> Path:
        """
        Append content to a note.

        Args:
            folder: Target folder
            filename: Note filename
            content: Content to append
            create: Create file if doesn't exist

        Returns:
            Path to file
        """
        folder_path = self.vault_path / folder
        folder_path.mkdir(parents=True, exist_ok=True)

        if not filename.endswith(".md"):
            filename = f"{filename}.md"

        file_path = folder_path / filename

        if not file_path.exists():
            if create:
                file_path.write_text(content, encoding='utf-8')
            else:
                raise FileNotFoundError(f"Note not found: {file_path}")
        else:
            existing = file_path.read_text(encoding='utf-8')
            file_path.write_text(existing + "\n" + content, encoding='utf-8')

        return file_path

    def read_note(self, folder: str, filename: str) -> Optional[str]:
        """
        Read a note from the vault.

        Args:
            folder: Source folder
            filename: Note filename

        Returns:
            Note content or None if not found
        """
        if not filename.endswith(".md"):
            filename = f"{filename}.md"

        file_path = self.vault_path / folder / filename

        if not file_path.exists():
            return None

        return file_path.read_text(encoding='utf-8')

    def delete_note(self, folder: str, filename: str) -> bool:
        """
        Delete a note from the vault.

        Args:
            folder: Source folder
            filename: Note filename

        Returns:
            True if deleted, False if not found
        """
        if not filename.endswith(".md"):
            filename = f"{filename}.md"

        file_path = self.vault_path / folder / filename

        if file_path.exists():
            file_path.unlink()
            return True
        return False

    def list_notes(self, folder: str) -> List[str]:
        """
        List all notes in a folder.

        Args:
            folder: Folder to list

        Returns:
            List of note filenames (without .md extension)
        """
        folder_path = self.vault_path / folder

        if not folder_path.exists():
            return []

        return [
            f.stem for f in folder_path.glob("*.md")
            if f.is_file()
        ]

    def get_daily_note_path(self, date: Optional[datetime] = None) -> Path:
        """
        Get the path to a daily note.

        Args:
            date: Date for the note (defaults to today)

        Returns:
            Path to daily note
        """
        if date is None:
            date = datetime.now()

        filename = date.strftime("%Y-%m-%d")
        return self.vault_path / "Daily" / f"{filename}.md"

    def exists(self, folder: str, filename: str) -> bool:
        """Check if a note exists."""
        if not filename.endswith(".md"):
            filename = f"{filename}.md"
        return (self.vault_path / folder / filename).exists()
