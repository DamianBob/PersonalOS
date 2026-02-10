#!/usr/bin/env python3
"""
Google Calendar Authentication Script

One-time authentication to generate token.json for Google Calendar access.
Run this before starting the dispatcher to authenticate with Google.
"""

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError


# Scopes required for calendar access
SCOPES = [
    'https://www.googleapis.com/auth/calendar',
    'https://www.googleapis.com/auth/calendar.events',
]


def authenticate():
    """
    Authenticate with Google and generate token.json.

    This will:
    1. Open your browser for Google OAuth
    2. Ask you to authorize the application
    3. Save the token to token.json
    """
    credentials_path = project_root / "credentials.json"
    token_path = project_root / "token.json"

    if not credentials_path.exists():
        print(f"[ERROR] credentials.json not found at {credentials_path}")
        print("Please download it from Google Cloud Console:")
        print("1. Go to https://console.cloud.google.com/apis/credentials")
        print("2. Create OAuth 2.0 Client ID (Desktop application)")
        print("3. Download credentials.json")
        return False

    print(f"[OK] Found credentials.json")

    creds = None

    # Load existing token if available
    if token_path.exists():
        print(f"[OK] Found existing token.json")
        creds = Credentials.from_authorized_user_file(str(token_path), SCOPES)

    # Refresh or create new token
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            print("[INFO] Refreshing expired token...")
            try:
                creds.refresh(Request())
                print("[OK] Token refreshed successfully")
            except Exception as e:
                print(f"[WARN] Token refresh failed: {e}")
                creds = None

        if not creds:
            print("\n[AUTH] Starting OAuth flow...")
            print("Your browser will open for Google authentication.")
            print("Please authorize the application to access your calendar.\n")

            flow = InstalledAppFlow.from_client_secrets_file(
                str(credentials_path), SCOPES
            )
            creds = flow.run_local_server(port=0)
            print("[OK] Authentication successful!")

        # Save the token
        with open(token_path, 'w') as token:
            token.write(creds.to_json())
        print(f"[OK] Token saved to {token_path}")
    else:
        print("[OK] Token is valid")

    # Test the connection
    print("\n[TEST] Testing calendar access...")
    try:
        service = build('calendar', 'v3', credentials=creds)
        calendar_list = service.calendarList().list().execute()
        calendars = calendar_list.get('items', [])

        print(f"[OK] Successfully connected to Google Calendar")
        print(f"[OK] Found {len(calendars)} calendar(s):")
        for cal in calendars[:5]:  # Show first 5
            primary = " (PRIMARY)" if cal.get('primary') else ""
            print(f"  - {cal.get('summary', 'Untitled')}{primary}")

        # Test event retrieval
        from datetime import datetime, timedelta
        now = datetime.utcnow()
        end = now + timedelta(days=7)

        events_result = service.events().list(
            calendarId='primary',
            timeMin=now.isoformat() + 'Z',
            timeMax=end.isoformat() + 'Z',
            maxResults=5,
            singleEvents=True,
            orderBy='startTime'
        ).execute()

        events = events_result.get('items', [])
        print(f"\n[OK] Found {len(events)} upcoming events in the next 7 days")

        if events:
            print("Sample events:")
            for event in events[:3]:
                start = event['start'].get('dateTime', event['start'].get('date'))
                print(f"  - {event.get('summary', 'No title')} ({start})")

        return True

    except HttpError as error:
        print(f"[ERROR] Calendar API error: {error}")
        return False
    except Exception as e:
        print(f"[ERROR] Error testing calendar: {e}")
        return False


if __name__ == "__main__":
    print("=" * 60)
    print("Google Calendar Authentication")
    print("=" * 60)
    print()

    success = authenticate()

    print()
    print("=" * 60)
    if success:
        print("[SUCCESS] AUTHENTICATION COMPLETE")
        print()
        print("You can now start the dispatcher:")
        print("  cd dispatcher && python -m dispatcher.main")
    else:
        print("[FAILED] AUTHENTICATION FAILED")
        print("Please fix the issues above and try again.")
    print("=" * 60)

    sys.exit(0 if success else 1)
