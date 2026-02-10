---
description: Authenticate Google Calendar API to enable calendar access in dispatcher
triggers: ["setup google calendar", "authenticate calendar", "calendar not working", "token.json missing"]
inputs: credentials.json file from Google Cloud Console
outputs: token.json file with OAuth2 credentials
---

# Authenticate Google Calendar

## Purpose

Generate the `token.json` file required for Google Calendar API access in the dispatcher. This is a one-time setup that must be completed before the dispatcher can access your Google Calendar.

## Prerequisites

1. **credentials.json** must exist in project root
   - Download from: https://console.cloud.google.com/apis/credentials
   - Create OAuth 2.0 Client ID (Desktop application type)
   - Download as `credentials.json` and place in project root

2. **Google Calendar API** must be enabled
   - Enable at: https://console.cloud.google.com/apis/library/calendar-json.googleapis.com

3. **Python dependencies** must be installed
   ```bash
   pip install google-auth-oauthlib google-auth-httplib2 google-api-python-client
   ```

## When to Run

Run this authentication script when:
- First setting up the dispatcher
- `token.json` is missing or deleted
- Getting "Google Calendar not configured" errors
- Token has expired and auto-refresh fails

## Execution

### Tool
```bash
python execution/authenticate_google_calendar.py
```

### What Happens

1. Script checks for `credentials.json`
2. Opens your browser to Google OAuth page
3. You authorize the application
4. Token is saved to `token.json`
5. Script tests the connection by:
   - Listing your calendars
   - Fetching upcoming events

### Expected Output

```
============================================================
Google Calendar Authentication
============================================================

✓ Found credentials.json
🔐 Starting OAuth flow...
Your browser will open for Google authentication.
Please authorize the application to access your calendar.

✓ Authentication successful!
✓ Token saved to /path/to/token.json

🧪 Testing calendar access...
✓ Successfully connected to Google Calendar
✓ Found 3 calendar(s):
  - Personal (PRIMARY)
  - Work
  - Family

✓ Found 5 upcoming events in the next 7 days
Sample events:
  - Team standup (2026-01-27T10:00:00-05:00)
  - Doctor appointment (2026-01-28T14:30:00-05:00)
  - Coffee with John (2026-01-29T15:00:00-05:00)

============================================================
✅ AUTHENTICATION COMPLETE

You can now start the dispatcher:
  cd dispatcher && python -m dispatcher.main
============================================================
```

## Verification

After running, verify:
1. `token.json` exists in project root
2. Start dispatcher and check health:
   ```bash
   cd dispatcher && python -m dispatcher.main
   ```
3. In health check output, look for:
   ```
   Calendar: OK
   ```

## Troubleshooting

### "credentials.json not found"
- Download OAuth credentials from Google Cloud Console
- Ensure it's named exactly `credentials.json`
- Place in project root (not in `dispatcher/` folder)

### "Access denied" during OAuth
- Make sure your Google account has access to the project
- Check if you're using the correct Google account
- Add your email as a test user in Google Cloud Console

### "Calendar API has not been used"
- Enable Google Calendar API in Google Cloud Console
- Wait 1-2 minutes for propagation
- Try again

### "Token refresh failed"
- Delete existing `token.json`
- Run authentication script again
- This generates a fresh token

### Browser doesn't open
- Script prints a URL - copy and paste into browser manually
- Complete OAuth flow
- Return to terminal

## Security Notes

1. **credentials.json** contains your OAuth client ID and secret
   - Already in `.gitignore` (should be)
   - Never commit to version control
   - Never share publicly

2. **token.json** contains your access token and refresh token
   - Already in `.gitignore` (should be)
   - Grants access to your calendar
   - Regenerate if compromised

3. **Scopes requested**
   - `https://www.googleapis.com/auth/calendar` (full calendar access)
   - `https://www.googleapis.com/auth/calendar.events` (event management)

## Integration with Dispatcher

Once authenticated, the dispatcher's calendar tools will work:

- `get_schedule` - View calendar for a specific date
- `create_calendar_event` - Create new events
- `check_free_time` - Find available time slots
- `get_upcoming_events` - List next N events
- `cancel_event` - Cancel/delete events

### Example Telegram Commands

After authentication, you can ask the dispatcher:
- "Do I have anything scheduled for today?"
- "What's on my calendar tomorrow?"
- "When am I free today?"
- "Schedule a meeting tomorrow at 2pm"
- "What are my upcoming events?"

## Token Expiration

- Tokens typically last 7 days
- Auto-refresh happens automatically in dispatcher
- If refresh fails, re-run this script
- No need to re-authenticate unless token is deleted

## Changelog

```
[2026-01-27] Created initial directive for Google Calendar authentication
```
