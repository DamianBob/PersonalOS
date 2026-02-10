"""
Calendar Tools

Tools for interacting with Google Calendar.
"""

from typing import Optional
from datetime import datetime, timedelta
from . import InternalTool, InternalToolRegistry, ToolCategory


# Tool definitions
GET_SCHEDULE_TOOL = InternalTool(
    id="get_schedule",
    name="Get Schedule",
    description="Get calendar events for a specific date or today.",
    category=ToolCategory.CALENDAR,
    parameters={
        "type": "object",
        "properties": {
            "date": {
                "type": "string",
                "description": "Date to check (YYYY-MM-DD) or 'today', 'tomorrow'. Default: today"
            }
        }
    },
    triggers=[
        "what's on my calendar",
        "show my schedule",
        "what do I have",
        "check my calendar",
        "view my schedule",
        "am i busy",
        "do i have events",
        "do i have meetings",
        "do i have appointments",
        "anything on my calendar"
    ]
)

CREATE_EVENT_TOOL = InternalTool(
    id="create_calendar_event",
    name="Create Calendar Event",
    description="Create a new calendar event.",
    category=ToolCategory.CALENDAR,
    parameters={
        "type": "object",
        "properties": {
            "title": {
                "type": "string",
                "description": "Event title"
            },
            "start": {
                "type": "string",
                "description": "Start time (YYYY-MM-DD HH:MM or relative like 'tomorrow at 2pm')"
            },
            "duration_minutes": {
                "type": "integer",
                "description": "Duration in minutes (default: 60)",
                "default": 60
            },
            "description": {
                "type": "string",
                "description": "Optional event description"
            },
            "location": {
                "type": "string",
                "description": "Optional event location"
            }
        },
        "required": ["title", "start"]
    },
    triggers=[
        "schedule an event",
        "schedule a meeting",
        "create an event",
        "create a meeting",
        "add an event",
        "add a meeting",
        "book a meeting",
        "set up an event",
        "set up a meeting",
        "add to calendar",
        "put on calendar"
    ]
)

CHECK_AVAILABILITY_TOOL = InternalTool(
    id="check_free_time",
    name="Check Free Time",
    description="Check when you're free on a given day.",
    category=ToolCategory.CALENDAR,
    parameters={
        "type": "object",
        "properties": {
            "date": {
                "type": "string",
                "description": "Date to check (YYYY-MM-DD) or 'today', 'tomorrow'"
            },
            "start_hour": {
                "type": "integer",
                "description": "Start of work day (default: 9)",
                "default": 9
            },
            "end_hour": {
                "type": "integer",
                "description": "End of work day (default: 18)",
                "default": 18
            }
        },
        "required": ["date"]
    },
    triggers=["when am I free", "availability", "free time", "open slots"]
)

GET_UPCOMING_TOOL = InternalTool(
    id="get_upcoming_events",
    name="Get Upcoming Events",
    description="Get your next N calendar events.",
    category=ToolCategory.CALENDAR,
    parameters={
        "type": "object",
        "properties": {
            "count": {
                "type": "integer",
                "description": "Number of events to show (default: 5)",
                "default": 5
            }
        }
    },
    triggers=["upcoming events", "next events", "what's coming up", "next meetings"]
)

CANCEL_EVENT_TOOL = InternalTool(
    id="cancel_event",
    name="Cancel Event",
    description="Cancel a calendar event by ID or by searching for it by title.",
    category=ToolCategory.CALENDAR,
    parameters={
        "type": "object",
        "properties": {
            "event_id": {
                "type": "string",
                "description": "Event ID to cancel"
            },
            "title_search": {
                "type": "string",
                "description": "Alternative: search for event by title to cancel"
            }
        }
    },
    triggers=["cancel event", "cancel meeting", "delete event", "remove from calendar"]
)


def register_calendar_tools(registry: InternalToolRegistry, calendar_client):
    """
    Register calendar tools with their handlers.

    Args:
        registry: Tool registry to register with
        calendar_client: GoogleCalendarClient instance
    """

    def parse_date(date_str: Optional[str]) -> datetime:
        """Parse date string to datetime."""
        if not date_str or date_str.lower() == "today":
            return datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
        elif date_str.lower() == "tomorrow":
            return (datetime.now() + timedelta(days=1)).replace(
                hour=0, minute=0, second=0, microsecond=0
            )
        else:
            try:
                return datetime.strptime(date_str, "%Y-%m-%d")
            except ValueError:
                return datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)

    def parse_datetime(dt_str: str) -> Optional[datetime]:
        """Parse datetime string supporting multiple formats."""
        dt_str = dt_str.lower().strip()
        now = datetime.now()

        # Try exact format first
        try:
            return datetime.strptime(dt_str, "%Y-%m-%d %H:%M")
        except ValueError:
            pass

        # Tomorrow at X
        if dt_str.startswith("tomorrow"):
            import re
            match = re.search(r'(\d{1,2})(?::(\d{2}))?\s*(am|pm)?', dt_str)
            if match:
                hour = int(match.group(1))
                minute = int(match.group(2) or 0)
                ampm = match.group(3)

                if ampm == "pm" and hour < 12:
                    hour += 12
                elif ampm == "am" and hour == 12:
                    hour = 0

                tomorrow = now + timedelta(days=1)
                return tomorrow.replace(hour=hour, minute=minute, second=0, microsecond=0)

        # Today at X
        if dt_str.startswith("today"):
            import re
            match = re.search(r'(\d{1,2})(?::(\d{2}))?\s*(am|pm)?', dt_str)
            if match:
                hour = int(match.group(1))
                minute = int(match.group(2) or 0)
                ampm = match.group(3)

                if ampm == "pm" and hour < 12:
                    hour += 12
                elif ampm == "am" and hour == 12:
                    hour = 0

                return now.replace(hour=hour, minute=minute, second=0, microsecond=0)

        return None

    async def get_schedule(date: Optional[str] = None, query: Optional[str] = None) -> str:
        """Get schedule for a date."""
        if not calendar_client.is_available():
            return "Google Calendar not configured. Please set up credentials.json"

        try:
            # If query is provided (from trigger matching), extract date from it
            if query and not date:
                query_lower = query.lower()
                if "tomorrow" in query_lower:
                    date = "tomorrow"
                elif "today" in query_lower or not date:
                    date = "today"
                # Could add more sophisticated date extraction here

            day = parse_date(date)
            day_end = day + timedelta(days=1)

            events = await calendar_client.list_events(
                start=day,
                end=day_end,
                max_results=20
            )

            if not events:
                day_name = day.strftime("%A, %B %d")
                return f"No events scheduled for {day_name}"

            day_name = day.strftime("%A, %B %d")
            output = f"Schedule for {day_name}:\n"

            for event in events:
                start = event.get("start_dt")
                if start:
                    time_str = start.strftime("%H:%M")
                else:
                    time_str = "All day"

                output += f"\n- {time_str}: {event['title']}"
                if event.get("location"):
                    output += f" @ {event['location']}"

            return output

        except Exception as e:
            return f"Error getting schedule: {str(e)}"

    async def create_calendar_event(
        title: Optional[str] = None,
        start: Optional[str] = None,
        duration_minutes: int = 60,
        description: Optional[str] = None,
        location: Optional[str] = None,
        query: Optional[str] = None
    ) -> str:
        """Create a calendar event."""
        if not calendar_client.is_available():
            return "Google Calendar not configured. Please set up credentials.json"

        try:
            # If called via trigger with query, need more info
            if query and (not title or not start):
                return "To create an event, please provide: title and start time. Example: 'Schedule a meeting tomorrow at 2pm'"

            start_dt = parse_datetime(start)
            if not start_dt:
                return f"Could not parse start time: '{start}'. Use format 'YYYY-MM-DD HH:MM' or 'tomorrow at 2pm'"

            end_dt = start_dt + timedelta(minutes=duration_minutes)

            event = await calendar_client.create_event(
                title=title,
                start=start_dt,
                end=end_dt,
                description=description,
                location=location
            )

            if event:
                time_str = start_dt.strftime("%Y-%m-%d at %H:%M")
                return f"Created event: '{title}' on {time_str} ({duration_minutes} min)"
            else:
                return "Failed to create event"

        except Exception as e:
            return f"Error creating event: {str(e)}"

    async def check_free_time(
        date: Optional[str] = None,
        start_hour: int = 9,
        end_hour: int = 18,
        query: Optional[str] = None
    ) -> str:
        """Check free time on a date."""
        if not calendar_client.is_available():
            return "Google Calendar not configured. Please set up credentials.json"

        try:
            # Extract date from query if provided
            if query and not date:
                query_lower = query.lower()
                if "tomorrow" in query_lower:
                    date = "tomorrow"
                else:
                    date = "today"

            day = parse_date(date)
            start = day.replace(hour=start_hour, minute=0)
            end = day.replace(hour=end_hour, minute=0)

            free_slots = await calendar_client.check_availability(start, end)

            if not free_slots:
                return f"No free time on {day.strftime('%A, %B %d')} between {start_hour}:00 and {end_hour}:00"

            day_name = day.strftime("%A, %B %d")
            output = f"Free time on {day_name}:\n"

            for slot in free_slots:
                slot_start = slot["start"].strftime("%H:%M")
                slot_end = slot["end"].strftime("%H:%M")
                duration = (slot["end"] - slot["start"]).total_seconds() / 3600
                output += f"\n- {slot_start} - {slot_end} ({duration:.1f} hours)"

            return output

        except Exception as e:
            return f"Error checking availability: {str(e)}"

    async def get_upcoming_events(count: int = 5, query: Optional[str] = None) -> str:
        """Get upcoming events."""
        if not calendar_client.is_available():
            return "Google Calendar not configured. Please set up credentials.json"

        try:
            events = await calendar_client.get_upcoming(count=count)

            if not events:
                return "No upcoming events"

            output = f"Next {len(events)} events:\n"

            for event in events:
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

                output += f"\n- {time_str}: {event['title']}"

            return output

        except Exception as e:
            return f"Error getting events: {str(e)}"

    async def cancel_event(
        event_id: Optional[str] = None,
        title_search: Optional[str] = None,
        query: Optional[str] = None
    ) -> str:
        """Cancel an event."""
        if not calendar_client.is_available():
            return "Google Calendar not configured. Please set up credentials.json"

        try:
            if not event_id and not title_search:
                return "Please provide either event_id or title_search"

            if event_id:
                success = await calendar_client.delete_event(event_id)
                if success:
                    return f"Cancelled event {event_id}"
                else:
                    return f"Could not cancel event {event_id}"

            if title_search:
                # Find the event first
                event = await calendar_client.find_event_by_title(title_search)
                if event:
                    success = await calendar_client.delete_event(event["id"])
                    if success:
                        return f"Cancelled event: '{event['title']}'"
                    else:
                        return f"Could not cancel event: '{event['title']}'"
                else:
                    return f"No event found matching '{title_search}'"

        except Exception as e:
            return f"Error cancelling event: {str(e)}"

    # Register all tools
    registry.register(GET_SCHEDULE_TOOL, get_schedule)
    registry.register(CREATE_EVENT_TOOL, create_calendar_event)
    registry.register(CHECK_AVAILABILITY_TOOL, check_free_time)
    registry.register(GET_UPCOMING_TOOL, get_upcoming_events)
    registry.register(CANCEL_EVENT_TOOL, cancel_event)
