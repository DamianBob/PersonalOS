#!/usr/bin/env python3
"""
Test Calendar Tool with Query Parameter

Verifies that calendar tools work when called with {"query": text}
(trigger matching behavior) instead of {"date": ...} (direct call).
"""

import sys
import asyncio
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from dispatcher.tools import get_tool_registry
from dispatcher.tools.calendar_tools import register_calendar_tools
from dispatcher.integrations.google_calendar import GoogleCalendarClient


async def test_query_parameter():
    """Test that calendar tools accept query parameter."""
    print("=" * 60)
    print("Calendar Tool Query Parameter Test")
    print("=" * 60)
    print()

    # Setup
    credentials_path = project_root / "credentials.json"
    token_path = project_root / "token.json"

    # Create calendar client
    calendar = GoogleCalendarClient(
        credentials_path=credentials_path,
        token_path=token_path,
        calendar_id="primary"
    )

    # Register tools
    internal_tools = get_tool_registry()
    register_calendar_tools(internal_tools, calendar)

    # Test 1: Call with query parameter (trigger matching behavior)
    print("[TEST 1] Calling get_schedule with query parameter...")
    try:
        handler = internal_tools.get_handler("get_schedule")
        result = await handler(query="do i have anything scheduled for today?")
        print("[OK] get_schedule accepts query parameter")
        print(f"Result preview: {result[:100]}...")
        print()
    except TypeError as e:
        print(f"[FAIL] get_schedule does not accept query parameter: {e}")
        print()
        return False

    # Test 2: Call with date parameter (direct call behavior)
    print("[TEST 2] Calling get_schedule with date parameter...")
    try:
        result = await handler(date="today")
        print("[OK] get_schedule accepts date parameter")
        print(f"Result preview: {result[:100]}...")
        print()
    except TypeError as e:
        print(f"[FAIL] get_schedule does not accept date parameter: {e}")
        print()
        return False

    # Test 3: Call with both parameters (shouldn't error)
    print("[TEST 3] Calling get_schedule with both parameters...")
    try:
        result = await handler(query="anything scheduled?", date="today")
        print("[OK] get_schedule accepts both parameters")
        print(f"Result preview: {result[:100]}...")
        print()
    except TypeError as e:
        print(f"[FAIL] get_schedule errors with both parameters: {e}")
        print()
        return False

    print("=" * 60)
    print("[SUCCESS] All tests passed!")
    print()
    print("The calendar tools now work correctly when called via:")
    print("  - Trigger matching: {'query': 'do i have anything scheduled?'}")
    print("  - Direct call: {'date': 'today'}")
    print("=" * 60)

    return True


if __name__ == "__main__":
    try:
        success = asyncio.run(test_query_parameter())
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"\n[ERROR] Test failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
