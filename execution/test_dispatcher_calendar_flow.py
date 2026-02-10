#!/usr/bin/env python3
"""
Test Complete Dispatcher Calendar Flow

Simulates the actual dispatcher flow with calendar query to verify
end-to-end behavior.
"""

import sys
import asyncio
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from dispatcher.discovery.unified import ToolRegistry
from dispatcher.tools import get_tool_registry
from dispatcher.tools.calendar_tools import register_calendar_tools
from dispatcher.integrations.google_calendar import GoogleCalendarClient


async def test_dispatcher_flow():
    """Test the complete flow from query to calendar data."""
    print("=" * 60)
    print("Dispatcher Calendar Flow Test")
    print("=" * 60)
    print()

    # Setup
    credentials_path = project_root / "credentials.json"
    token_path = project_root / "token.json"
    skills_path = project_root / ".claude" / "skills"
    directives_path = project_root / "directives"

    # Create calendar client
    calendar = GoogleCalendarClient(
        credentials_path=credentials_path,
        token_path=token_path,
        calendar_id="primary"
    )

    # Register tools
    internal_tools = get_tool_registry()
    register_calendar_tools(internal_tools, calendar)

    tool_registry = ToolRegistry(
        skills_path=skills_path,
        directives_path=directives_path,
        cache_ttl=60
    )
    tool_registry.set_internal_tool_registry(internal_tools)

    # Simulate user query
    user_query = "do i have something scheduled for today?"
    print(f"User Query: '{user_query}'")
    print()

    # Step 1: Trigger matching
    print("[Step 1] Checking trigger matches...")
    matched_tools = tool_registry.find_by_trigger(user_query)

    if matched_tools:
        tool = matched_tools[0]
        print(f"[OK] Matched tool: {tool.id} ({tool.name})")
        print(f"     Description: {tool.description}")
        print()

        # Step 2: Execute the tool
        print("[Step 2] Executing tool...")
        try:
            # Get the handler and execute
            handler = internal_tools.get_handler(tool.id)
            if handler:
                result = await handler(date="today")
                print("[OK] Tool executed successfully")
                print()
                print("=" * 60)
                print("RESULT:")
                print("=" * 60)
                print(result)
                print("=" * 60)
                return True
            else:
                print(f"[ERROR] No handler found for {tool.id}")
                return False
        except Exception as e:
            print(f"[ERROR] Execution failed: {e}")
            import traceback
            traceback.print_exc()
            return False
    else:
        print("[FAIL] No tool matched!")
        print("       This query would fall back to Qwen LLM.")
        print("       Expected: get_schedule tool should match")
        return False


if __name__ == "__main__":
    print()
    try:
        success = asyncio.run(test_dispatcher_flow())
        print()
        if success:
            print("[SUCCESS] Calendar flow works correctly!")
            print()
            print("When you restart the dispatcher and ask:")
            print("  'do i have something scheduled for today?'")
            print()
            print("It will:")
            print("  1. Match the 'get_schedule' tool via trigger 'scheduled'")
            print("  2. Execute the calendar tool handler")
            print("  3. Return your actual calendar events")
            print()
        else:
            print("[FAILED] Flow test failed. See errors above.")
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n[CANCELLED] Test interrupted")
        sys.exit(1)
    except Exception as e:
        print(f"\n[ERROR] {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
