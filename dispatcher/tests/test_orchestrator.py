"""
Tests for the orchestrator.
"""

import pytest
from pathlib import Path
from unittest.mock import Mock, AsyncMock, patch
import asyncio

from dispatcher.core.state import ConversationState, StateManager
from dispatcher.core.confirmation import (
    requires_confirmation,
    is_affirmative,
    is_negative,
    ConfirmationGate
)


class TestConversationState:
    """Tests for ConversationState."""

    def test_add_message(self):
        """Test adding messages to state."""
        state = ConversationState(user_id=123, chat_id=456)

        state.add_message("user", "Hello")
        state.add_message("assistant", "Hi there")

        assert len(state.messages) == 2
        assert state.messages[0]["role"] == "user"
        assert state.messages[1]["content"] == "Hi there"

    def test_message_limit(self):
        """Test that messages are limited to 20."""
        state = ConversationState(user_id=123, chat_id=456)

        for i in range(25):
            state.add_message("user", f"Message {i}")

        assert len(state.messages) == 20
        # Should have messages 5-24 (last 20)
        assert "Message 5" in state.messages[0]["content"]

    def test_pending_confirmation(self):
        """Test pending confirmation management."""
        state = ConversationState(user_id=123, chat_id=456)

        state.set_pending_confirmation(
            tool_id="test_tool",
            tool_name="Test Tool",
            parameters={"foo": "bar"}
        )

        assert state.pending_confirmation is not None
        assert state.pending_confirmation["tool_id"] == "test_tool"

        state.clear_pending_confirmation()
        assert state.pending_confirmation is None


class TestStateManager:
    """Tests for StateManager."""

    def test_get_or_create(self):
        """Test getting or creating state."""
        manager = StateManager()

        state1 = manager.get_or_create_state(123, 456)
        state2 = manager.get_or_create_state(123, 456)

        assert state1 is state2  # Same object

    def test_clear_state(self):
        """Test clearing state."""
        manager = StateManager()

        manager.get_or_create_state(123, 456)
        manager.clear_state(123)

        assert manager.get_state(123) is None


class TestConfirmation:
    """Tests for confirmation logic."""

    def test_requires_confirmation_keywords(self):
        """Test keyword-based confirmation detection."""
        assert requires_confirmation("apify_scraper") is True
        assert requires_confirmation("smartlead_campaign") is True
        assert requires_confirmation("simple_tool") is False

    def test_requires_confirmation_content(self):
        """Test content-based confirmation detection."""
        content_with_paid = "This tool uses Apify for scraping."
        content_without_paid = "This is a simple utility tool."

        assert requires_confirmation("tool", content_with_paid) is True
        assert requires_confirmation("tool", content_without_paid) is False

    def test_affirmative_responses(self):
        """Test affirmative response detection."""
        assert is_affirmative("yes") is True
        assert is_affirmative("YES") is True
        assert is_affirmative("y") is True
        assert is_affirmative("confirm") is True
        assert is_affirmative("maybe") is False

    def test_negative_responses(self):
        """Test negative response detection."""
        assert is_negative("no") is True
        assert is_negative("NO") is True
        assert is_negative("n") is True
        assert is_negative("cancel") is True
        assert is_negative("maybe") is False


class TestConfirmationGate:
    """Tests for ConfirmationGate."""

    def test_create_and_process_request(self):
        """Test creating and processing confirmation requests."""
        gate = ConfirmationGate()

        # Create request
        request = gate.create_request(
            tool_id="test_tool",
            tool_name="Test Tool",
            parameters={"key": "value"},
            user_id=123
        )

        assert gate.has_pending(123) is True

        # Process affirmative response
        result = gate.process_response(123, "yes")

        assert result is not None
        assert result.tool_id == "test_tool"
        assert gate.has_pending(123) is False

    def test_cancel_request(self):
        """Test cancelling a request."""
        gate = ConfirmationGate()

        gate.create_request(
            tool_id="test_tool",
            tool_name="Test Tool",
            parameters={},
            user_id=123
        )

        result = gate.process_response(123, "no")

        assert result is None
        assert gate.has_pending(123) is False


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
