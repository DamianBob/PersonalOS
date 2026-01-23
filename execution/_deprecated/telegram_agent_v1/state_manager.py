"""
State Manager

Tracks conversation state for multi-turn interactions (clarification dialogs).
Uses Modal Dict for persistence across invocations.
"""

import json
import time
from typing import Dict, Any, Optional, List
from dataclasses import dataclass, asdict, field


@dataclass
class ConversationState:
    """Represents the state of an ongoing conversation with a user."""
    user_id: int
    chat_id: int
    pending_tool_id: Optional[str] = None
    pending_parameters: Optional[Dict[str, Any]] = None
    missing_params: Optional[List[str]] = None
    history: Optional[List[Dict]] = None
    last_activity: float = 0.0

    def to_dict(self) -> Dict:
        """Convert to dictionary for serialization."""
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict) -> "ConversationState":
        """Create from dictionary."""
        return cls(**data)


class StateManager:
    """
    Manages conversation state using Modal's Dict for persistence.
    Falls back to in-memory dict for local development.
    """

    def __init__(self, use_modal: bool = True):
        """
        Initialize the state manager.

        Args:
            use_modal: If True, use Modal Dict for persistence. Otherwise use local dict.
        """
        self.use_modal = use_modal
        self._local_store: Dict[int, ConversationState] = {}
        self._modal_dict = None

        if use_modal:
            try:
                import modal
                self._modal_dict = modal.Dict.from_name(
                    "telegram-agent-state",
                    create_if_missing=True
                )
            except Exception:
                # Fall back to local if Modal not available
                self.use_modal = False

    def get_state(self, user_id: int) -> Optional[ConversationState]:
        """
        Get conversation state for a user.

        Args:
            user_id: Telegram user ID

        Returns:
            ConversationState if exists, None otherwise
        """
        key = f"user:{user_id}"

        if self.use_modal and self._modal_dict:
            try:
                data = self._modal_dict.get(key)
                if data:
                    return ConversationState.from_dict(json.loads(data))
            except KeyError:
                return None
        else:
            return self._local_store.get(user_id)

        return None

    def set_state(self, state: ConversationState) -> None:
        """
        Save conversation state.

        Args:
            state: ConversationState to save
        """
        key = f"user:{state.user_id}"
        state.last_activity = time.time()

        if self.use_modal and self._modal_dict:
            self._modal_dict[key] = json.dumps(state.to_dict())
        else:
            self._local_store[state.user_id] = state

    def clear_state(self, user_id: int) -> None:
        """
        Clear conversation state (after successful execution or timeout).

        Args:
            user_id: Telegram user ID
        """
        key = f"user:{user_id}"

        if self.use_modal and self._modal_dict:
            try:
                del self._modal_dict[key]
            except KeyError:
                pass
        else:
            self._local_store.pop(user_id, None)

    def is_stale(self, state: ConversationState, timeout: int = 300) -> bool:
        """
        Check if state is stale (user abandoned clarification flow).

        Args:
            state: ConversationState to check
            timeout: Timeout in seconds (default 5 minutes)

        Returns:
            True if state is older than timeout
        """
        return (time.time() - state.last_activity) > timeout
