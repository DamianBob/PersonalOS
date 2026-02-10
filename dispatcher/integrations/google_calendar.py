"""
Google Calendar Integration

OAuth2-based client for Google Calendar API.
Reuses existing credentials.json / token.json from project root.
"""

import asyncio
import logging
import os
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Optional, List, Dict, Any
from functools import partial

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from tenacity import (
    retry,
    stop_after_attempt,
    wait_exponential,
    retry_if_exception_type,
    before_sleep_log
)


logger = logging.getLogger(__name__)

# Scopes required for calendar access
SCOPES = [
    'https://www.googleapis.com/auth/calendar',
    'https://www.googleapis.com/auth/calendar.events',
]


class GoogleCalendarClient:
    """
    Async client for Google Calendar API.

    Handles OAuth2 authentication and provides methods for:
    - Listing events
    - Creating events
    - Checking availability
    - Deleting/updating events
    """

    def __init__(
        self,
        credentials_path: Path,
        token_path: Path,
        calendar_id: str = "primary",
        user_timezone: Optional[str] = None
    ):
        """
        Initialize the calendar client.

        Args:
            credentials_path: Path to OAuth2 credentials.json
            token_path: Path to store/load token.json
            calendar_id: Calendar ID to use (default: "primary")
            user_timezone: User's timezone (e.g., 'America/New_York'). If None, will be fetched from calendar settings.
        """
        self.credentials_path = Path(credentials_path).resolve()
        self.token_path = Path(token_path).resolve()
        self.calendar_id = calendar_id
        self.user_timezone = user_timezone
        self._service = None
        self._credentials = None
        self._refresh_lock = asyncio.Lock()

        # Validate paths for security (no traversal outside project)
        project_root = Path(__file__).parent.parent.parent
        if not self.credentials_path.is_relative_to(project_root):
            raise ValueError(f"Credentials path {self.credentials_path} outside project root")
        if not self.token_path.is_relative_to(project_root):
            raise ValueError(f"Token path {self.token_path} outside project root")

    async def _get_credentials(self) -> Optional[Credentials]:
        """Load or create OAuth2 credentials with proper locking and security."""
        creds = None

        # Load existing token
        if self.token_path.exists():
            creds = Credentials.from_authorized_user_file(
                str(self.token_path), SCOPES
            )

        # Refresh or create new token
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                # Use lock to prevent race conditions during refresh
                async with self._refresh_lock:
                    # Double-check after acquiring lock
                    if creds.expired:
                        try:
                            await self._run_sync(creds.refresh, Request())
                        except Exception as e:
                            logger.warning(f"Token refresh failed: {e}")
                            creds = None

            if not creds:
                if not self.credentials_path.exists():
                    logger.error(f"Credentials file not found: {self.credentials_path}")
                    return None

                # Run OAuth flow in executor
                def run_flow():
                    flow = InstalledAppFlow.from_client_secrets_file(
                        str(self.credentials_path), SCOPES
                    )
                    return flow.run_local_server(port=0)

                creds = await self._run_sync(run_flow)

            # Save the token with secure permissions (0o600)
            with open(self.token_path, 'w') as token:
                token.write(creds.to_json())

            # Set secure file permissions (owner read/write only)
            if os.name != 'nt':  # Unix-like systems
                os.chmod(self.token_path, 0o600)

        return creds

    async def _get_service(self):
        """Get or create the Calendar API service."""
        if self._service is None:
            self._credentials = await self._get_credentials()
            if self._credentials:
                self._service = build('calendar', 'v3', credentials=self._credentials)

                # Fetch timezone from calendar settings if not provided
                if self.user_timezone is None:
                    try:
                        def get_settings():
                            return self._service.settings().get(setting='timezone').execute()

                        settings = await self._run_sync(get_settings)
                        self.user_timezone = settings.get('value', 'UTC')
                        logger.info(f"Fetched calendar timezone: {self.user_timezone}")
                    except Exception as e:
                        logger.warning(f"Failed to fetch calendar timezone: {e}, defaulting to UTC")
                        self.user_timezone = 'UTC'
        return self._service

    async def _run_sync(self, func, *args, **kwargs):
        """Run a synchronous function in an executor."""
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(
            None, partial(func, *args, **kwargs)
        )

    def _validate_title(self, title: str) -> None:
        """Validate event title."""
        if not title or not title.strip():
            raise ValueError("Title cannot be empty")
        if len(title) > 1024:
            raise ValueError(f"Title too long: {len(title)} chars (max 1024)")

    def _validate_email(self, email: str) -> None:
        """Validate email format."""
        email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(email_pattern, email):
            raise ValueError(f"Invalid email format: {email}")

    def _validate_dates(self, start: datetime, end: datetime) -> None:
        """Validate date order."""
        if start >= end:
            raise ValueError(f"Start time ({start}) must be before end time ({end})")

    @retry(
        retry=retry_if_exception_type((HttpError,)),
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        before_sleep=before_sleep_log(logger, logging.WARNING),
        reraise=True
    )
    async def _api_call_with_retry(self, func):
        """Execute API call with retry logic and rate limit handling."""
        try:
            return await self._run_sync(func)
        except HttpError as e:
            if e.resp.status == 429:
                # Rate limit exceeded
                retry_after = int(e.resp.get('Retry-After', 60))
                logger.warning(f"Rate limit hit, waiting {retry_after}s")
                await asyncio.sleep(retry_after)
                raise  # Will trigger retry
            elif e.resp.status == 403:
                # Quota exceeded or permission denied
                error_content = e.content.decode('utf-8') if e.content else ''
                if 'quota' in error_content.lower():
                    logger.error("API quota exceeded")
                    raise ValueError("Google Calendar API quota exceeded. Please try again later.")
                else:
                    logger.error(f"Permission denied: {error_content}")
                    raise ValueError("Permission denied. Check calendar permissions.")
            raise

    def is_available(self) -> bool:
        """Check if calendar is available (credentials exist)."""
        return self.credentials_path.exists()

    async def list_events(
        self,
        start: Optional[datetime] = None,
        end: Optional[datetime] = None,
        max_results: int = 10
    ) -> List[Dict[str, Any]]:
        """
        List events in a time range.

        Args:
            start: Start of time range (default: now)
            end: End of time range (default: 7 days from now)
            max_results: Maximum events to return

        Returns:
            List of event dicts
        """
        service = await self._get_service()
        if not service:
            return []

        if start is None:
            start = datetime.now(timezone.utc)
        if end is None:
            end = start + timedelta(days=7)

        try:
            def fetch():
                return service.events().list(
                    calendarId=self.calendar_id,
                    timeMin=start.isoformat(),
                    timeMax=end.isoformat(),
                    maxResults=max_results,
                    singleEvents=True,
                    orderBy='startTime'
                ).execute()

            result = await self._api_call_with_retry(fetch)
            events = result.get('items', [])

            # Normalize event format
            return [self._normalize_event(e) for e in events]

        except HttpError as e:
            logger.error(f"Calendar API error: {e}")
            return []
        except ValueError as e:
            logger.error(f"Calendar API quota/permission error: {e}")
            return []

    async def get_upcoming(self, count: int = 5) -> List[Dict[str, Any]]:
        """
        Get the next N upcoming events.

        Args:
            count: Number of events to return

        Returns:
            List of upcoming events
        """
        return await self.list_events(
            start=datetime.now(timezone.utc),
            max_results=count
        )

    async def create_event(
        self,
        title: str,
        start: datetime,
        end: datetime,
        description: Optional[str] = None,
        location: Optional[str] = None,
        attendees: Optional[List[str]] = None
    ) -> Optional[Dict[str, Any]]:
        """
        Create a calendar event.

        Args:
            title: Event title
            start: Event start time
            end: Event end time
            description: Optional description
            location: Optional location
            attendees: Optional list of attendee emails

        Returns:
            Created event dict or None on failure
        """
        # Input validation
        try:
            self._validate_title(title)
            self._validate_dates(start, end)
            if attendees:
                for email in attendees:
                    self._validate_email(email)
        except ValueError as e:
            logger.error(f"Input validation failed: {e}")
            return None

        service = await self._get_service()
        if not service:
            return None

        event = {
            'summary': title,
            'start': {
                'dateTime': start.isoformat(),
                'timeZone': self.user_timezone,
            },
            'end': {
                'dateTime': end.isoformat(),
                'timeZone': self.user_timezone,
            },
        }

        if description:
            event['description'] = description
        if location:
            event['location'] = location
        if attendees:
            event['attendees'] = [{'email': email} for email in attendees]

        try:
            def create():
                return service.events().insert(
                    calendarId=self.calendar_id,
                    body=event
                ).execute()

            result = await self._api_call_with_retry(create)
            return self._normalize_event(result)

        except HttpError as e:
            logger.error(f"Error creating event: {e}")
            return None
        except ValueError as e:
            logger.error(f"API quota/permission error: {e}")
            return None

    async def check_availability(
        self,
        start: datetime,
        end: datetime
    ) -> List[Dict[str, Any]]:
        """
        Check availability and return free time slots.

        Args:
            start: Start of period to check
            end: End of period to check

        Returns:
            List of free time slot dicts with 'start' and 'end' keys
        """
        events = await self.list_events(start=start, end=end, max_results=50)

        if not events:
            return [{"start": start, "end": end}]

        free_slots = []
        current_time = start

        for event in events:
            event_start = event.get("start_dt")
            event_end = event.get("end_dt")

            if event_start and current_time < event_start:
                # There's a gap before this event
                free_slots.append({
                    "start": current_time,
                    "end": event_start
                })

            if event_end:
                current_time = max(current_time, event_end)

        # Check for gap after last event
        if current_time < end:
            free_slots.append({
                "start": current_time,
                "end": end
            })

        return free_slots

    async def delete_event(self, event_id: str) -> bool:
        """
        Delete an event by ID.

        Args:
            event_id: The event ID to delete

        Returns:
            True if deleted, False otherwise
        """
        service = await self._get_service()
        if not service:
            return False

        try:
            def delete():
                service.events().delete(
                    calendarId=self.calendar_id,
                    eventId=event_id
                ).execute()

            await self._api_call_with_retry(delete)
            return True

        except HttpError as e:
            logger.error(f"Error deleting event: {e}")
            return False
        except ValueError as e:
            logger.error(f"API quota/permission error: {e}")
            return False

    async def update_event(
        self,
        event_id: str,
        updates: Dict[str, Any]
    ) -> Optional[Dict[str, Any]]:
        """
        Update an event.

        Args:
            event_id: The event ID to update
            updates: Dict of fields to update (title, description, start, end, location)

        Returns:
            Updated event or None on failure
        """
        # Input validation
        try:
            if 'title' in updates:
                self._validate_title(updates['title'])
            if 'start' in updates and 'end' in updates:
                self._validate_dates(updates['start'], updates['end'])
        except ValueError as e:
            logger.error(f"Input validation failed: {e}")
            return None

        service = await self._get_service()
        if not service:
            return None

        try:
            # First get the current event
            def get_event():
                return service.events().get(
                    calendarId=self.calendar_id,
                    eventId=event_id
                ).execute()

            event = await self._api_call_with_retry(get_event)

            # Apply updates
            if 'title' in updates:
                event['summary'] = updates['title']
            if 'description' in updates:
                event['description'] = updates['description']
            if 'location' in updates:
                event['location'] = updates['location']
            if 'start' in updates:
                event['start'] = {
                    'dateTime': updates['start'].isoformat(),
                    'timeZone': self.user_timezone
                }
            if 'end' in updates:
                event['end'] = {
                    'dateTime': updates['end'].isoformat(),
                    'timeZone': self.user_timezone
                }

            def update():
                return service.events().update(
                    calendarId=self.calendar_id,
                    eventId=event_id,
                    body=event
                ).execute()

            result = await self._api_call_with_retry(update)
            return self._normalize_event(result)

        except HttpError as e:
            logger.error(f"Error updating event: {e}")
            return None
        except ValueError as e:
            logger.error(f"API quota/permission error: {e}")
            return None

    async def find_event_by_title(
        self,
        title: str,
        start: Optional[datetime] = None,
        end: Optional[datetime] = None
    ) -> Optional[Dict[str, Any]]:
        """
        Find an event by title (partial match).

        Args:
            title: Title to search for
            start: Start of search range
            end: End of search range

        Returns:
            First matching event or None
        """
        events = await self.list_events(start=start, end=end, max_results=50)

        title_lower = title.lower()
        for event in events:
            if title_lower in event.get("title", "").lower():
                return event

        return None

    def _normalize_event(self, event: Dict[str, Any]) -> Dict[str, Any]:
        """Normalize Google Calendar event to a simpler format."""
        start = event.get('start', {})
        end = event.get('end', {})

        # Parse datetime
        start_str = start.get('dateTime') or start.get('date')
        end_str = end.get('dateTime') or end.get('date')

        start_dt = None
        end_dt = None

        if start_str:
            try:
                # Handle timezone suffix
                if start_str.endswith('Z'):
                    start_dt = datetime.fromisoformat(start_str.replace('Z', '+00:00'))
                elif '+' in start_str or start_str.count('-') > 2:
                    start_dt = datetime.fromisoformat(start_str)
                else:
                    start_dt = datetime.fromisoformat(start_str)
            except ValueError:
                pass

        if end_str:
            try:
                if end_str.endswith('Z'):
                    end_dt = datetime.fromisoformat(end_str.replace('Z', '+00:00'))
                elif '+' in end_str or end_str.count('-') > 2:
                    end_dt = datetime.fromisoformat(end_str)
                else:
                    end_dt = datetime.fromisoformat(end_str)
            except ValueError:
                pass

        return {
            "id": event.get('id'),
            "title": event.get('summary', 'No title'),
            "description": event.get('description'),
            "location": event.get('location'),
            "start": start_str,
            "end": end_str,
            "start_dt": start_dt,
            "end_dt": end_dt,
            "link": event.get('htmlLink'),
            "status": event.get('status'),
            "attendees": [
                a.get('email') for a in event.get('attendees', [])
            ]
        }
