"""
Conversation Memory

Stores and retrieves conversation history in Obsidian.
"""

from datetime import datetime
from pathlib import Path
from typing import List, Dict, Optional
import logging

from .vault import VaultManager
from .templates import NoteTemplates

logger = logging.getLogger(__name__)


class ConversationMemory:
    """
    Manages conversation history storage in Obsidian vault.

    Features:
    - Automatic session tracking
    - Daily summaries
    - Searchable history
    """

    def __init__(self, vault: VaultManager):
        """
        Initialize conversation memory.

        Args:
            vault: VaultManager instance
        """
        self.vault = vault
        self.templates = NoteTemplates()
        self._current_session_id: Optional[str] = None

    def start_session(self, user_id: int) -> str:
        """
        Start a new conversation session.

        Args:
            user_id: User identifier

        Returns:
            Session ID
        """
        now = datetime.now()
        self._current_session_id = now.strftime("%Y-%m-%d-%H-%M-%S")

        # Create session note
        content = self.templates.conversation_start(
            session_id=self._current_session_id,
            user_id=user_id,
            timestamp=now
        )

        self.vault.write_note(
            folder="Conversations",
            filename=self._current_session_id,
            content=content
        )

        # Update daily note
        self._update_daily_note(f"Session started: [[{self._current_session_id}]]")

        return self._current_session_id

    def add_message(
        self,
        role: str,
        content: str,
        session_id: Optional[str] = None
    ):
        """
        Add a message to the current session.

        Args:
            role: Message role (user/assistant)
            content: Message content
            session_id: Optional session ID override
        """
        sid = session_id or self._current_session_id
        if not sid:
            # Auto-start session
            sid = self.start_session(0)

        now = datetime.now()
        timestamp = now.strftime("%H:%M:%S")

        message_entry = f"\n### {timestamp} [{role}]\n{content}\n"

        self.vault.append_note(
            folder="Conversations",
            filename=sid,
            content=message_entry
        )

    def end_session(self, summary: Optional[str] = None):
        """
        End the current session.

        Args:
            summary: Optional session summary
        """
        if not self._current_session_id:
            return

        now = datetime.now()

        # Add session end marker
        end_content = f"\n---\n**Session ended:** {now.strftime('%H:%M:%S')}\n"
        if summary:
            end_content += f"\n**Summary:** {summary}\n"

        self.vault.append_note(
            folder="Conversations",
            filename=self._current_session_id,
            content=end_content
        )

        # Update daily note
        self._update_daily_note(f"Session ended: [[{self._current_session_id}]]")

        self._current_session_id = None

    def get_recent_messages(
        self,
        count: int = 10,
        session_id: Optional[str] = None
    ) -> List[Dict[str, str]]:
        """
        Get recent messages from a session.

        Args:
            count: Number of messages to retrieve
            session_id: Session ID (defaults to current)

        Returns:
            List of message dicts with role and content
        """
        sid = session_id or self._current_session_id
        if not sid:
            return []

        content = self.vault.read_note("Conversations", sid)
        if not content:
            return []

        # Parse messages from markdown
        messages = []
        current_role = None
        current_content = []

        for line in content.split("\n"):
            if line.startswith("### ") and "[" in line:
                # Save previous message
                if current_role and current_content:
                    messages.append({
                        "role": current_role,
                        "content": "\n".join(current_content).strip()
                    })

                # Parse new message header
                if "[user]" in line.lower():
                    current_role = "user"
                elif "[assistant]" in line.lower():
                    current_role = "assistant"
                else:
                    current_role = None
                current_content = []
            elif current_role:
                current_content.append(line)

        # Save last message
        if current_role and current_content:
            messages.append({
                "role": current_role,
                "content": "\n".join(current_content).strip()
            })

        return messages[-count:]

    def store_learning(self, topic: str, content: str):
        """
        Store a learning/insight in the vault.

        Args:
            topic: Learning topic
            content: Learning content
        """
        note_content = self.templates.learning_note(
            topic=topic,
            content=content,
            timestamp=datetime.now()
        )

        # Use topic as filename (sanitized)
        filename = self._sanitize_filename(topic)

        try:
            self.vault.write_note(
                folder="Learnings",
                filename=filename,
                content=note_content
            )
        except FileExistsError:
            # Append to existing learning
            self.vault.append_note(
                folder="Learnings",
                filename=filename,
                content=f"\n---\n**Update:** {datetime.now().strftime('%Y-%m-%d %H:%M')}\n\n{content}"
            )

    def store_entity(
        self,
        entity_type: str,
        name: str,
        info: Dict[str, str]
    ):
        """
        Store information about an entity (person, company, project).

        Args:
            entity_type: Type of entity (People, Companies, Projects)
            name: Entity name
            info: Dictionary of information about the entity
        """
        note_content = self.templates.entity_note(
            entity_type=entity_type,
            name=name,
            info=info,
            timestamp=datetime.now()
        )

        filename = self._sanitize_filename(name)
        folder = f"Entities/{entity_type}"

        try:
            self.vault.write_note(
                folder=folder,
                filename=filename,
                content=note_content
            )
        except FileExistsError:
            # Update existing entity
            update = "\n---\n**Updated:** {}\n\n".format(
                datetime.now().strftime('%Y-%m-%d %H:%M')
            )
            for key, value in info.items():
                update += f"- **{key}:** {value}\n"

            self.vault.append_note(
                folder=folder,
                filename=filename,
                content=update
            )

    def add_pending_task(self, task: str, context: Optional[str] = None):
        """
        Add a pending task/reminder.

        Args:
            task: Task description
            context: Optional context
        """
        now = datetime.now()
        date_str = now.strftime("%Y-%m-%d")
        time_str = now.strftime("%H:%M")

        entry = f"\n- [ ] {task}"
        if context:
            entry += f" (Context: {context})"
        entry += f" - Added {date_str} {time_str}\n"

        self.vault.append_note(
            folder="Pending",
            filename="tasks",
            content=entry,
            create=True
        )

    def _update_daily_note(self, entry: str):
        """Update today's daily note with an entry."""
        now = datetime.now()
        date_str = now.strftime("%Y-%m-%d")
        time_str = now.strftime("%H:%M")

        content = self.vault.read_note("Daily", date_str)

        if content is None:
            # Create new daily note
            content = self.templates.daily_note(now)
            self.vault.write_note(
                folder="Daily",
                filename=date_str,
                content=content
            )

        # Append entry
        self.vault.append_note(
            folder="Daily",
            filename=date_str,
            content=f"\n- {time_str}: {entry}"
        )

    def _sanitize_filename(self, name: str) -> str:
        """Sanitize a string for use as filename."""
        # Remove/replace invalid characters
        invalid_chars = '<>:"/\\|?*'
        result = name
        for char in invalid_chars:
            result = result.replace(char, '-')
        return result[:50]  # Limit length
