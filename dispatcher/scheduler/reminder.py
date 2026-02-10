"""
Reminder Scheduler

APScheduler-based reminder system with SQLite persistence.
Sends notifications via Telegram.
"""

import asyncio
import uuid
import re
import logging
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional, List, Dict, Any, Callable
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.jobstores.sqlalchemy import SQLAlchemyJobStore
from apscheduler.triggers.date import DateTrigger


logger = logging.getLogger(__name__)


class ReminderScheduler:
    """
    Manages scheduled reminders using APScheduler.

    Features:
    - SQLite persistence (reminders survive restarts)
    - Natural language time parsing
    - Telegram notifications
    - Calendar event linking
    """

    def __init__(
        self,
        db_path: Path,
        timezone: str = "UTC",
        notification_callback: Optional[Callable] = None
    ):
        """
        Initialize the reminder scheduler.

        Args:
            db_path: Path to SQLite database for job storage
            timezone: Timezone for scheduling (e.g., "America/New_York")
            notification_callback: Async function to call when reminder fires.
                                   Signature: async def callback(message: str, reminder_id: str)
        """
        self.db_path = Path(db_path)
        self.timezone = timezone
        self.notification_callback = notification_callback
        self._reminder_metadata: Dict[str, Dict[str, Any]] = {}

        # Ensure parent directory exists
        self.db_path.parent.mkdir(parents=True, exist_ok=True)

        # Configure job stores
        jobstores = {
            'default': SQLAlchemyJobStore(url=f'sqlite:///{self.db_path}')
        }

        # Create scheduler
        self.scheduler = AsyncIOScheduler(
            jobstores=jobstores,
            timezone=timezone
        )

    def start(self):
        """Start the scheduler."""
        if not self.scheduler.running:
            self.scheduler.start()
            logger.info(f"Reminder scheduler started (timezone: {self.timezone})")

    def shutdown(self):
        """Shutdown the scheduler gracefully."""
        if self.scheduler.running:
            self.scheduler.shutdown(wait=False)
            logger.info("Reminder scheduler stopped")

    def parse_datetime(self, datetime_str: str) -> Optional[datetime]:
        """
        Parse a datetime string, supporting multiple formats.

        Supported formats:
        - "YYYY-MM-DD HH:MM"
        - "HH:MM" (today)
        - "tomorrow at HH:MM"
        - "in X minutes/hours/days"
        - "today at HH:MM"

        Args:
            datetime_str: Time string to parse

        Returns:
            datetime object or None if parsing fails
        """
        datetime_str = datetime_str.lower().strip()
        now = datetime.now()

        # Exact datetime: "2025-01-15 14:30"
        try:
            return datetime.strptime(datetime_str, "%Y-%m-%d %H:%M")
        except ValueError:
            pass

        # Just time: "14:30" -> today at that time
        time_match = re.match(r'^(\d{1,2}):(\d{2})(?:\s*(am|pm))?$', datetime_str)
        if time_match:
            hour = int(time_match.group(1))
            minute = int(time_match.group(2))
            ampm = time_match.group(3)

            if ampm == "pm" and hour < 12:
                hour += 12
            elif ampm == "am" and hour == 12:
                hour = 0

            result = now.replace(hour=hour, minute=minute, second=0, microsecond=0)
            if result <= now:
                result += timedelta(days=1)  # Push to tomorrow if time passed
            return result

        # Relative: "in 30 minutes", "in 2 hours", "in 1 day"
        relative_match = re.match(r'^in\s+(\d+)\s+(minute|minutes|min|hour|hours|hr|day|days)$', datetime_str)
        if relative_match:
            amount = int(relative_match.group(1))
            unit = relative_match.group(2)

            if 'minute' in unit or unit == 'min':
                return now + timedelta(minutes=amount)
            elif 'hour' in unit or unit == 'hr':
                return now + timedelta(hours=amount)
            elif 'day' in unit:
                return now + timedelta(days=amount)

        # Tomorrow: "tomorrow at 9am"
        tomorrow_match = re.match(r'^tomorrow\s+(?:at\s+)?(\d{1,2}):?(\d{2})?\s*(am|pm)?$', datetime_str)
        if tomorrow_match:
            hour = int(tomorrow_match.group(1))
            minute = int(tomorrow_match.group(2) or 0)
            ampm = tomorrow_match.group(3)

            if ampm == "pm" and hour < 12:
                hour += 12
            elif ampm == "am" and hour == 12:
                hour = 0

            tomorrow = now + timedelta(days=1)
            return tomorrow.replace(hour=hour, minute=minute, second=0, microsecond=0)

        # Today at: "today at 3pm"
        today_match = re.match(r'^today\s+(?:at\s+)?(\d{1,2}):?(\d{2})?\s*(am|pm)?$', datetime_str)
        if today_match:
            hour = int(today_match.group(1))
            minute = int(today_match.group(2) or 0)
            ampm = today_match.group(3)

            if ampm == "pm" and hour < 12:
                hour += 12
            elif ampm == "am" and hour == 12:
                hour = 0

            return now.replace(hour=hour, minute=minute, second=0, microsecond=0)

        return None

    async def _reminder_fired(self, reminder_id: str, message: str):
        """
        Called when a reminder fires.

        Args:
            reminder_id: The reminder's unique ID
            message: The reminder message
        """
        logger.info(f"Reminder fired: {reminder_id} - {message}")

        if self.notification_callback:
            try:
                await self.notification_callback(message, reminder_id)
            except Exception as e:
                logger.error(f"Error sending reminder notification: {e}")

        # Clean up metadata
        self._reminder_metadata.pop(reminder_id, None)

    async def schedule_reminder(
        self,
        message: str,
        run_time: datetime,
        calendar_event_id: Optional[str] = None
    ) -> str:
        """
        Schedule a new reminder.

        Args:
            message: The reminder message
            run_time: When to fire the reminder
            calendar_event_id: Optional linked calendar event

        Returns:
            The reminder ID
        """
        reminder_id = str(uuid.uuid4())[:8]

        # Store metadata (not persisted in job store)
        self._reminder_metadata[reminder_id] = {
            "message": message,
            "run_time": run_time,
            "calendar_event_id": calendar_event_id,
            "created_at": datetime.now()
        }

        # Schedule the job
        self.scheduler.add_job(
            self._reminder_fired,
            trigger=DateTrigger(run_date=run_time),
            args=[reminder_id, message],
            id=reminder_id,
            name=f"reminder_{reminder_id}",
            replace_existing=True
        )

        logger.info(f"Scheduled reminder {reminder_id} for {run_time}: {message}")
        return reminder_id

    def get_pending_reminders(self, limit: int = 10) -> List[Dict[str, Any]]:
        """
        Get all pending reminders.

        Args:
            limit: Maximum reminders to return

        Returns:
            List of reminder dicts with id, message, run_time, calendar_event_id
        """
        reminders = []

        for job in self.scheduler.get_jobs():
            if job.id in self._reminder_metadata:
                meta = self._reminder_metadata[job.id]
                reminders.append({
                    "id": job.id,
                    "message": meta.get("message", ""),
                    "run_time": job.next_run_time,
                    "calendar_event_id": meta.get("calendar_event_id"),
                    "created_at": meta.get("created_at")
                })
            else:
                # Job exists but metadata was lost (after restart)
                # Try to extract message from job args
                message = job.args[1] if len(job.args) > 1 else "Reminder"
                reminders.append({
                    "id": job.id,
                    "message": message,
                    "run_time": job.next_run_time,
                    "calendar_event_id": None,
                    "created_at": None
                })

        # Sort by run time
        reminders.sort(key=lambda r: r["run_time"] or datetime.max)

        return reminders[:limit]

    def cancel_reminder(self, reminder_id: str) -> bool:
        """
        Cancel a reminder by ID.

        Args:
            reminder_id: The reminder ID to cancel

        Returns:
            True if cancelled, False if not found
        """
        try:
            self.scheduler.remove_job(reminder_id)
            self._reminder_metadata.pop(reminder_id, None)
            logger.info(f"Cancelled reminder {reminder_id}")
            return True
        except Exception:
            return False

    def cancel_by_message(self, message_match: str) -> int:
        """
        Cancel all reminders containing the given text.

        Args:
            message_match: Text to match in reminder messages

        Returns:
            Number of reminders cancelled
        """
        cancelled = 0
        message_match = message_match.lower()

        for job in self.scheduler.get_jobs():
            message = ""
            if job.id in self._reminder_metadata:
                message = self._reminder_metadata[job.id].get("message", "")
            elif len(job.args) > 1:
                message = job.args[1]

            if message_match in message.lower():
                self.cancel_reminder(job.id)
                cancelled += 1

        return cancelled

    def get_stats(self) -> Dict[str, Any]:
        """Get scheduler statistics."""
        jobs = self.scheduler.get_jobs()
        return {
            "pending_count": len(jobs),
            "running": self.scheduler.running,
            "timezone": self.timezone
        }
