#!/usr/bin/env python3
"""
Verify Dispatcher Calendar Access

Tests that the dispatcher can access Google Calendar through its integration.
"""

import sys
import asyncio
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from dispatcher.integrations.google_calendar import GoogleCalendarClient
from datetime import datetime, timedelta


async def test_calendar():
    """Test calendar access through dispatcher's integration."""
    print("=" * 60)
    print("Dispatcher Calendar Integration Test")
    print("=" * 60)
    print()

    # Initialize calendar client with dispatcher's paths
    credentials_path = project_root / "credentials.json"
    token_path = project_root / "token.json"

    client = GoogleCalendarClient(
        credentials_path=credentials_path,
        token_path=token_path,
        calendar_id="primary"
    )

    # Check availability
    print("[CHECK] Checking if calendar is available...")
    if not client.is_available():
        print("[ERROR] Calendar not available - credentials.json missing")
        return False
    print("[OK] Calendar is available")

    # Test getting today's schedule
    print("\n[TEST] Getting today's schedule...")
    try:
        today = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
        tomorrow = today + timedelta(days=1)

        events = await client.list_events(
            start=today,
            end=tomorrow,
            max_results=10
        )

        if events:
            print(f"[OK] Found {len(events)} event(s) today:")
            for event in events:
                start = event.get("start_dt")
                if start:
                    time_str = start.strftime("%H:%M")
                else:
                    time_str = "All day"
                title = event.get("title", "No title")
                print(f"  - {time_str}: {title}")
        else:
            print("[OK] No events scheduled for today")

    except Exception as e:
        print(f"[ERROR] Failed to get schedule: {e}")
        return False

    # Test getting upcoming events
    print("\n[TEST] Getting upcoming events...")
    try:
        upcoming = await client.get_upcoming(count=5)

        if upcoming:
            print(f"[OK] Found {len(upcoming)} upcoming event(s):")
            for event in upcoming:
                start = event.get("start_dt")
                if start:
                    if start.date() == datetime.now().date():
                        time_str = f"Today at {start.strftime('%H:%M')}"
                    elif start.date() == (datetime.now() + timedelta(days=1)).date():
                        time_str = f"Tomorrow at {start.strftime('%H:%M')}"
                    else:
                        time_str = start.strftime("%a %b %d at %H:%M")
                else:
                    time_str = event.get("start", "TBD")

                title = event.get("title", "No title")
                print(f"  - {time_str}: {title}")
        else:
            print("[OK] No upcoming events")

    except Exception as e:
        print(f"[ERROR] Failed to get upcoming events: {e}")
        return False

    print("\n" + "=" * 60)
    print("[SUCCESS] All tests passed!")
    print()
    print("The dispatcher can now access your Google Calendar.")
    print("You can ask it things like:")
    print("  - 'Do I have anything scheduled for today?'")
    print("  - 'What's on my calendar tomorrow?'")
    print("  - 'When am I free today?'")
    print("  - 'Schedule a meeting tomorrow at 2pm'")
    print("=" * 60)

    return True


if __name__ == "__main__":
    try:
        success = asyncio.run(test_calendar())
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n[CANCELLED] Test interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n[ERROR] Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
