"""
Reminder Tools

Tools for scheduling and managing reminders.
"""

from typing import Optional
from datetime import datetime
from . import InternalTool, InternalToolRegistry, ToolCategory


# Tool definitions
SET_REMINDER_TOOL = InternalTool(
    id="set_reminder",
    name="Set Reminder",
    description="Schedule a reminder notification. Can specify exact time or relative time.",
    category=ToolCategory.REMINDER,
    parameters={
        "type": "object",
        "properties": {
            "message": {
                "type": "string",
                "description": "The reminder message to send"
            },
            "datetime_str": {
                "type": "string",
                "description": "When to send the reminder. Format: 'YYYY-MM-DD HH:MM' or relative like 'in 30 minutes', 'tomorrow at 9am'"
            },
            "calendar_event_id": {
                "type": "string",
                "description": "Optional: Link to a calendar event"
            }
        },
        "required": ["message", "datetime_str"]
    },
    triggers=["remind me", "set reminder", "remind at", "reminder for", "don't let me forget"]
)

LIST_REMINDERS_TOOL = InternalTool(
    id="list_reminders",
    name="List Reminders",
    description="Show all pending reminders.",
    category=ToolCategory.REMINDER,
    parameters={
        "type": "object",
        "properties": {
            "limit": {
                "type": "integer",
                "description": "Maximum reminders to show (default: 10)",
                "default": 10
            }
        }
    },
    triggers=["show reminders", "list reminders", "what reminders", "pending reminders", "my reminders"]
)

CANCEL_REMINDER_TOOL = InternalTool(
    id="cancel_reminder",
    name="Cancel Reminder",
    description="Cancel a scheduled reminder by its ID or by matching message text.",
    category=ToolCategory.REMINDER,
    parameters={
        "type": "object",
        "properties": {
            "reminder_id": {
                "type": "string",
                "description": "The reminder ID to cancel"
            },
            "message_match": {
                "type": "string",
                "description": "Alternative: cancel reminder containing this text"
            }
        }
    },
    triggers=["cancel reminder", "delete reminder", "remove reminder", "stop reminder"]
)


def register_reminder_tools(registry: InternalToolRegistry, scheduler_manager):
    """
    Register reminder tools with their handlers.

    Args:
        registry: Tool registry to register with
        scheduler_manager: ReminderScheduler instance for operations
    """

    async def set_reminder(
        message: str = None,
        datetime_str: str = None,
        calendar_event_id: Optional[str] = None,
        query: Optional[str] = None
    ) -> str:
        """Schedule a new reminder."""
        try:
            # If called via trigger with query, need parsing
            if query and (not message or not datetime_str):
                return "To set a reminder, please provide: message and time. Example: 'remind me at 3pm to call John'"

            # Parse the datetime
            reminder_time = scheduler_manager.parse_datetime(datetime_str)

            if not reminder_time:
                return f"Could not parse time: '{datetime_str}'. Use format 'YYYY-MM-DD HH:MM' or relative like 'in 30 minutes'"

            if reminder_time <= datetime.now():
                return "Cannot set reminder in the past"

            # Schedule the reminder
            reminder_id = await scheduler_manager.schedule_reminder(
                message=message,
                run_time=reminder_time,
                calendar_event_id=calendar_event_id
            )

            formatted_time = reminder_time.strftime("%Y-%m-%d %H:%M")
            return f"Reminder set for {formatted_time}: '{message}' (ID: {reminder_id})"

        except Exception as e:
            return f"Error setting reminder: {str(e)}"

    async def list_reminders(limit: int = 10, query: Optional[str] = None) -> str:
        """List pending reminders."""
        try:
            reminders = scheduler_manager.get_pending_reminders(limit=limit)

            if not reminders:
                return "No pending reminders"

            output = f"Pending reminders ({len(reminders)}):\n"
            for r in reminders:
                time_str = r["run_time"].strftime("%Y-%m-%d %H:%M")
                output += f"\n- [{r['id'][:8]}] {time_str}: {r['message']}"
                if r.get("calendar_event_id"):
                    output += " 📅"

            return output

        except Exception as e:
            return f"Error listing reminders: {str(e)}"

    async def cancel_reminder(
        reminder_id: Optional[str] = None,
        message_match: Optional[str] = None,
        query: Optional[str] = None
    ) -> str:
        """Cancel a reminder."""
        try:
            if not reminder_id and not message_match:
                return "Please provide either reminder_id or message_match"

            if reminder_id:
                success = scheduler_manager.cancel_reminder(reminder_id)
                if success:
                    return f"Cancelled reminder {reminder_id}"
                else:
                    return f"Reminder {reminder_id} not found"

            if message_match:
                cancelled = scheduler_manager.cancel_by_message(message_match)
                if cancelled:
                    return f"Cancelled {cancelled} reminder(s) matching '{message_match}'"
                else:
                    return f"No reminders found matching '{message_match}'"

        except Exception as e:
            return f"Error cancelling reminder: {str(e)}"

    # Register all tools
    registry.register(SET_REMINDER_TOOL, set_reminder)
    registry.register(LIST_REMINDERS_TOOL, list_reminders)
    registry.register(CANCEL_REMINDER_TOOL, cancel_reminder)
