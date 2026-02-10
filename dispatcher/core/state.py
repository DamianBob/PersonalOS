"""
Conversation State Management

Tracks multi-turn conversations and pending confirmations.
"""

import time
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field


@dataclass
class ConversationState:
    """State for a single conversation."""
    user_id: int
    chat_id: int
    messages: List[Dict[str, str]] = field(default_factory=list)
    pending_confirmation: Optional[Dict[str, Any]] = None
    last_activity: float = field(default_factory=time.time)

    def add_message(self, role: str, content: str):
        """Add a message to the conversation history."""
        self.messages.append({"role": role, "content": content})
        self.last_activity = time.time()

        # Keep only last 20 messages to manage context
        if len(self.messages) > 20:
            self.messages = self.messages[-20:]

    def set_pending_confirmation(
        self,
        tool_id: str,
        tool_name: str,
        parameters: Dict[str, Any]
    ):
        """Set a pending tool confirmation."""
        self.pending_confirmation = {
            "tool_id": tool_id,
            "tool_name": tool_name,
            "parameters": parameters,
            "timestamp": time.time()
        }
        self.last_activity = time.time()

    def clear_pending_confirmation(self):
        """Clear pending confirmation."""
        self.pending_confirmation = None

    def is_stale(self, timeout: int = 300) -> bool:
        """Check if conversation is stale (no activity in timeout seconds)."""
        return (time.time() - self.last_activity) > timeout


class StateManager:
    """
    Manages conversation states for multiple users.

    In-memory storage with automatic cleanup of stale states.
    """

    def __init__(self, stale_timeout: int = 300):
        """
        Initialize the state manager.

        Args:
            stale_timeout: Seconds before a conversation is considered stale
        """
        self._states: Dict[int, ConversationState] = {}
        self._stale_timeout = stale_timeout

    def get_state(self, user_id: int) -> Optional[ConversationState]:
        """
        Get state for a user, if it exists and isn't stale.

        Args:
            user_id: Telegram user ID

        Returns:
            ConversationState or None
        """
        state = self._states.get(user_id)
        if state and not state.is_stale(self._stale_timeout):
            return state
        return None

    def get_or_create_state(self, user_id: int, chat_id: int) -> ConversationState:
        """
        Get existing state or create a new one.

        Args:
            user_id: Telegram user ID
            chat_id: Telegram chat ID

        Returns:
            ConversationState
        """
        state = self.get_state(user_id)
        if state:
            return state

        state = ConversationState(user_id=user_id, chat_id=chat_id)
        self._states[user_id] = state
        return state

    def clear_state(self, user_id: int):
        """Clear state for a user."""
        self._states.pop(user_id, None)

    def cleanup_stale(self, max_age_hours: Optional[int] = None):
        """
        Remove all stale states.

        Args:
            max_age_hours: Maximum age in hours (default: uses stale_timeout)
        """
        if max_age_hours is not None:
            timeout = max_age_hours * 3600  # Convert hours to seconds
        else:
            timeout = self._stale_timeout

        stale_users = [
            uid for uid, state in self._states.items()
            if state.is_stale(timeout)
        ]
        for uid in stale_users:
            del self._states[uid]

    def has_pending_confirmation(self, user_id: int) -> bool:
        """Check if user has a pending confirmation."""
        state = self.get_state(user_id)
        return state is not None and state.pending_confirmation is not None
