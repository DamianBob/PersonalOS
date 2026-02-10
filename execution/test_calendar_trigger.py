#!/usr/bin/env python3
"""
Test Calendar Tool Trigger Matching

Verifies that calendar queries trigger the calendar tool, not RAG search.
"""

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from dispatcher.discovery.unified import ToolRegistry
from dispatcher.tools import get_tool_registry
from dispatcher.tools.calendar_tools import register_calendar_tools
from dispatcher.tools.rag_tools import register_rag_tools
from dispatcher.integrations.google_calendar import GoogleCalendarClient
from dispatcher.rag.manager import RAGManager
from dispatcher.rag.embeddings import EmbeddingClient
from dispatcher.rag.vectorstore import VectorStore


def test_trigger_matching():
    """Test that calendar queries match calendar tool, not RAG tool."""
    print("=" * 60)
    print("Calendar Tool Trigger Test")
    print("=" * 60)
    print()

    # Set up paths
    credentials_path = project_root / "credentials.json"
    token_path = project_root / "token.json"
    skills_path = project_root / ".claude" / "skills"
    directives_path = project_root / "directives"
    data_path = project_root / "dispatcher" / "data"

    # Create calendar client
    calendar = GoogleCalendarClient(
        credentials_path=credentials_path,
        token_path=token_path,
        calendar_id="primary"
    )

    # Create RAG manager (dummy for testing)
    embedding_client = EmbeddingClient(
        base_url="http://localhost:11434",
        model="nomic-embed-text"
    )

    def dummy_embed(text):
        return [0.0] * 768  # Dummy embedding

    vector_store = VectorStore(
        persist_path=data_path / "chroma",
        embedding_fn=dummy_embed
    )

    rag_manager = RAGManager(
        embedding_client=embedding_client,
        vector_store=vector_store,
        vault_path=project_root / "dispatcher" / "vault",
        directives_path=directives_path,
        skills_path=skills_path
    )

    # Set up tool registry
    internal_tools = get_tool_registry()
    register_calendar_tools(internal_tools, calendar)
    register_rag_tools(internal_tools, rag_manager)

    tool_registry = ToolRegistry(
        skills_path=skills_path,
        directives_path=directives_path,
        cache_ttl=60
    )
    tool_registry.set_internal_tool_registry(internal_tools)

    # Test queries
    test_cases = [
        ("do i have anything scheduled for today?", "get_schedule"),
        ("do i have something scheduled for today?", "get_schedule"),
        ("Do I have anything scheduler for today", "get_schedule"),  # TYPO: scheduler
        ("Do I have anything scheduled today", "get_schedule"),
        ("what's on my calendar", "get_schedule"),
        ("whats on my calander", "get_schedule"),  # TYPO: calander
        ("any events today", "get_schedule"),
        ("am i busy tomorrow", "get_schedule"),
        ("meetings today", "get_schedule"),
        ("any meetins today", "get_schedule"),  # TYPO: meetins
        ("calendar for tomorrow", "get_schedule"),
        ("do I have notes about John", "search_memory"),
        ("what did we discuss", "search_memory"),
        ("remember that meeting", "search_memory"),
    ]

    print("Testing trigger matching:\n")
    all_passed = True

    for query, expected_tool in test_cases:
        matches = tool_registry.find_by_trigger(query)

        if matches:
            actual_tool = matches[0].id
            passed = actual_tool == expected_tool
            status = "[PASS]" if passed else "[FAIL]"

            if not passed:
                all_passed = False
                print(f"{status} '{query}'")
                print(f"      Expected: {expected_tool}")
                print(f"      Got: {actual_tool}\n")
            else:
                print(f"{status} '{query}' -> {actual_tool}")
        else:
            all_passed = False
            print(f"[FAIL] '{query}'")
            print(f"      Expected: {expected_tool}")
            print(f"      Got: No matches\n")

    print()
    print("=" * 60)
    if all_passed:
        print("[SUCCESS] All trigger tests passed!")
        print()
        print("The dispatcher will now correctly route calendar queries")
        print("to the calendar tool instead of RAG search.")
    else:
        print("[FAILED] Some tests failed. See output above.")
    print("=" * 60)

    return all_passed


if __name__ == "__main__":
    try:
        success = test_trigger_matching()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"\n[ERROR] Test failed with exception: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
