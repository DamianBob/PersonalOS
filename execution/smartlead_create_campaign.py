"""
SmartLead Campaign Creator

Creates plain-text cold email campaigns in SmartLead with:
- User-provided or AI-generated email copy
- Region-based timezone scheduling
- All available sender accounts
- CSV lead import with batching
- No tracking (plain text only)
- Global lead deduplication via Google Sheets tracking

8-Step API Workflow:
1. Deduplicate leads against global tracking sheet
2. Create campaign
3. Add email sequences
4. Configure settings (plain text, no tracking)
5. Set schedule (timezone, days, hours)
6. Get all email accounts
7. Attach email accounts to campaign
8. Add leads from CSV (batched 100 per request)
9. Log leads to global tracking sheet

Usage:
    python3 execution/smartlead_create_campaign.py \
        --campaign_name "Q1 Outreach - Tech Startups" \
        --csv_path "/path/to/leads.csv" \
        --region "US Eastern" \
        --schedule_days "Monday,Tuesday,Wednesday,Thursday,Friday" \
        --schedule_start_hour 9 \
        --schedule_end_hour 17 \
        --sequences_json '{"sequences": [...]}' \
        --daily_limit 30

Or with sequences from file:
    python3 execution/smartlead_create_campaign.py \
        --campaign_name "Q1 Outreach" \
        --csv_path "leads.csv" \
        --region "US Eastern" \
        --schedule_days "Monday,Tuesday,Wednesday,Thursday,Friday" \
        --schedule_start_hour 9 \
        --schedule_end_hour 17 \
        --sequences_file "generated_copy.json" \
        --daily_limit 30

To skip deduplication (use all leads from CSV):
    Add --skip_deduplication flag
"""

import os
import sys
import json
import argparse
import logging
import time
import re
from pathlib import Path

import requests
import pandas as pd
from dotenv import load_dotenv

# Import lead tracker for deduplication
from lead_tracker import check_duplicates, log_leads

# Load environment variables
load_dotenv()

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger("smartlead-campaign")

# Constants
SMARTLEAD_API_BASE = "https://server.smartlead.ai/api/v1"
RATE_LIMIT_DELAY = 0.2  # 200ms between requests (5 req/sec, well under 10/2sec limit)
MAX_LEADS_PER_BATCH = 100
EMAIL_REGEX = re.compile(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$')

# Region to IANA Timezone mapping
TIMEZONE_MAP = {
    "US Eastern": "America/New_York",
    "US Central": "America/Chicago",
    "US Mountain": "America/Denver",
    "US Pacific": "America/Los_Angeles",
    "UK": "Europe/London",
    "EU Central": "Europe/Berlin",
    "EU Western": "Europe/Paris",
    "Asia Singapore": "Asia/Singapore",
    "Asia Tokyo": "Asia/Tokyo",
    "Australia Sydney": "Australia/Sydney",
    "Australia Melbourne": "Australia/Melbourne"
}

# Day name to number mapping (SmartLead uses 0=Sunday)
DAY_MAP = {
    "Sunday": 0,
    "Monday": 1,
    "Tuesday": 2,
    "Wednesday": 3,
    "Thursday": 4,
    "Friday": 5,
    "Saturday": 6
}


def get_api_key() -> str:
    """Get SmartLead API key from environment."""
    api_key = os.getenv("SMARTLEAD_API_KEY")
    if not api_key:
        logger.error("SMARTLEAD_API_KEY not found in .env file")
        logger.error("Please add your SmartLead API key to the .env file")
        sys.exit(1)
    return api_key


def validate_inputs(
    region: str,
    schedule_days: list[str],
    schedule_start_hour: int,
    schedule_end_hour: int,
    csv_path: Path
):
    """Validate all inputs before starting API calls."""
    # Validate region/timezone
    if region not in TIMEZONE_MAP:
        logger.error(f"Invalid region: {region}")
        logger.error(f"Valid regions: {', '.join(TIMEZONE_MAP.keys())}")
        sys.exit(1)

    # Validate days
    for day in schedule_days:
        if day not in DAY_MAP:
            logger.error(f"Invalid day: {day}")
            logger.error(f"Valid days: {', '.join(DAY_MAP.keys())}")
            sys.exit(1)

    # Validate hours
    if not (0 <= schedule_start_hour <= 23):
        logger.error(f"Invalid start hour: {schedule_start_hour} (must be 0-23)")
        sys.exit(1)
    if not (0 <= schedule_end_hour <= 23):
        logger.error(f"Invalid end hour: {schedule_end_hour} (must be 0-23)")
        sys.exit(1)
    if schedule_start_hour >= schedule_end_hour:
        logger.error(f"Start hour ({schedule_start_hour}) must be before end hour ({schedule_end_hour})")
        sys.exit(1)

    # Validate CSV exists
    if not csv_path.exists():
        logger.error(f"CSV file not found: {csv_path}")
        sys.exit(1)

    logger.info("✓ Input validation passed")


def api_request(method: str, endpoint: str, api_key: str, data: dict = None, max_retries: int = 3) -> dict:
    """Make API request with retry logic and rate limiting."""
    url = f"{SMARTLEAD_API_BASE}{endpoint}"
    params = {"api_key": api_key}

    for attempt in range(max_retries):
        try:
            if method == "GET":
                response = requests.get(url, params=params, timeout=30)
            elif method == "POST":
                response = requests.post(url, params=params, json=data, timeout=30)
            else:
                raise ValueError(f"Unsupported method: {method}")

            # Rate limiting
            time.sleep(RATE_LIMIT_DELAY)

            # Check response
            if response.status_code == 200:
                return response.json()
            elif response.status_code == 400:
                # Sanitize response to prevent API key exposure
                error_text = response.text
                if api_key in error_text:
                    error_text = error_text.replace(api_key, "***REDACTED***")
                logger.error(f"API Error 400: {error_text}")
                return response.json() if response.text else {}
            elif response.status_code == 404:
                # Sanitize response to prevent API key exposure
                error_text = response.text
                if api_key in error_text:
                    error_text = error_text.replace(api_key, "***REDACTED***")
                logger.error(f"API Error 404: {error_text}")
                return {}
            else:
                logger.warning(f"Attempt {attempt + 1}/{max_retries} failed: HTTP {response.status_code}")
                if attempt < max_retries - 1:
                    time.sleep(2 ** attempt)  # Exponential backoff
                continue

        except requests.exceptions.RequestException as e:
            logger.warning(f"Attempt {attempt + 1}/{max_retries} failed: {e}")
            if attempt < max_retries - 1:
                time.sleep(2 ** attempt)
            continue

    logger.error(f"All {max_retries} attempts failed for {method} {endpoint}")
    sys.exit(1)


def create_campaign(campaign_name: str, api_key: str) -> int:
    """Step 1: Create campaign."""
    logger.info(f"Step 1/7: Creating campaign '{campaign_name}'...")

    data = {
        "name": campaign_name,
        "client_id": None
    }

    response = api_request("POST", "/campaigns/create", api_key, data)

    if not response.get("ok"):
        logger.error(f"Failed to create campaign: {response}")
        sys.exit(1)

    campaign_id = response.get("id")
    logger.info(f"✓ Campaign created with ID: {campaign_id}")
    return campaign_id


def add_email_sequences(campaign_id: int, sequences: list[dict], api_key: str):
    """Step 2: Add email sequences to campaign."""
    logger.info(f"Step 2/7: Adding {len(sequences)} email sequences...")

    # Transform sequences to SmartLead format
    smartlead_sequences = []
    for seq in sequences:
        seq_data = {
            "seq_number": seq["seq_number"],
            "seq_delay_details": {"delay_in_days": seq["delay_days"]},
            "seq_variants": [{
                "subject": seq["subject"],
                "email_body": seq['body'].replace('\n', '<br>'),  # Convert newlines to HTML breaks for proper formatting
                "variant_label": "A"
            }]
        }
        # Don't include 'id' field when creating new sequences
        smartlead_sequences.append(seq_data)

    data = {"sequences": smartlead_sequences}

    response = api_request("POST", f"/campaigns/{campaign_id}/sequences", api_key, data)

    if not response.get("ok"):
        logger.error(f"Failed to add sequences: {response}")
        sys.exit(1)

    logger.info(f"✓ Added {len(sequences)} email sequences")


def configure_settings(campaign_id: int, api_key: str):
    """Step 3: Configure campaign settings (plain text, no tracking)."""
    logger.info("Step 3/7: Configuring campaign settings (plain text, no tracking)...")

    data = {
        "send_as_plain_text": True,
        "track_settings": ["DONT_TRACK_EMAIL_OPEN", "DONT_TRACK_LINK_CLICK"],
        "stop_lead_settings": "REPLY_TO_AN_EMAIL"
    }

    response = api_request("POST", f"/campaigns/{campaign_id}/settings", api_key, data)

    if not response.get("ok"):
        logger.error(f"Failed to configure settings: {response}")
        sys.exit(1)

    logger.info("✓ Campaign settings configured (plain text, no tracking)")


def set_schedule(
    campaign_id: int,
    region: str,
    schedule_days: list[str],
    schedule_start_hour: int,
    schedule_end_hour: int,
    daily_limit: int,
    api_key: str,
    schedule_start_time: str = None
):
    """Step 4: Set campaign schedule."""
    logger.info(f"Step 4/7: Setting schedule (timezone: {region})...")

    timezone = TIMEZONE_MAP[region]
    days_of_week = [DAY_MAP[day] for day in schedule_days]
    start_hour = f"{schedule_start_hour:02d}:00"
    end_hour = f"{schedule_end_hour:02d}:00"

    data = {
        "timezone": timezone,
        "days_of_the_week": days_of_week,
        "start_hour": start_hour,
        "end_hour": end_hour,
        "min_time_btw_emails": 10,
        "max_new_leads_per_day": daily_limit  # Will be multiplied by num senders automatically
    }

    if schedule_start_time:
        data["schedule_start_time"] = schedule_start_time
        logger.info(f"Campaign scheduled to start: {schedule_start_time}")

    response = api_request("POST", f"/campaigns/{campaign_id}/schedule", api_key, data)

    if not response.get("ok"):
        error = response.get("error", "Unknown error")
        logger.error(f"Failed to set schedule: {error}")
        sys.exit(1)

    logger.info(f"✓ Schedule set: {', '.join(schedule_days)} {start_hour}-{end_hour} ({timezone})")


def get_email_accounts(api_key: str) -> list[int]:
    """Step 5: Get all available email accounts."""
    logger.info("Step 5/7: Fetching available email accounts...")

    response = api_request("GET", "/email-accounts/", api_key)

    if not isinstance(response, list):
        logger.error(f"Unexpected response format: {response}")
        sys.exit(1)

    # Filter for working accounts
    working_accounts = [
        acc for acc in response
        if acc.get("is_smtp_success") and acc.get("is_imap_success")
    ]

    if not working_accounts:
        logger.error("No working email accounts found in SmartLead")
        logger.error("Please connect and verify at least one email account in SmartLead first")
        sys.exit(1)

    account_ids = [acc["id"] for acc in working_accounts]
    logger.info(f"✓ Found {len(account_ids)} working email accounts")

    # Log account details
    for acc in working_accounts:
        logger.info(f"  - {acc.get('from_email')} (daily limit: {acc.get('message_per_day', 'N/A')})")

    return account_ids


def attach_email_accounts(campaign_id: int, account_ids: list[int], api_key: str):
    """Step 6: Attach all email accounts to campaign."""
    logger.info(f"Step 6/7: Attaching {len(account_ids)} email accounts to campaign...")

    data = {"email_account_ids": account_ids}

    response = api_request("POST", f"/campaigns/{campaign_id}/email-accounts", api_key, data)

    if not response.get("ok"):
        logger.error(f"Failed to attach email accounts: {response}")
        sys.exit(1)

    logger.info(f"✓ Attached {len(account_ids)} email accounts to campaign")


def load_and_add_leads(campaign_id: int, csv_path: Path, api_key: str) -> int:
    """Step 7: Load leads from CSV and add to campaign in batches."""
    logger.info(f"Step 7/7: Loading leads from CSV...")

    # Load CSV
    try:
        df = pd.read_csv(csv_path)
    except Exception as e:
        logger.error(f"Failed to read CSV: {e}")
        sys.exit(1)

    # Validate required columns
    required_cols = ["email"]
    missing_cols = [col for col in required_cols if col not in df.columns]
    if missing_cols:
        logger.error(f"CSV missing required columns: {', '.join(missing_cols)}")
        logger.error(f"Available columns: {', '.join(df.columns)}")
        sys.exit(1)

    # Prepare lead data with validation
    leads = []
    invalid_emails = []

    for idx, row in df.iterrows():
        email = row["email"]

        # Validate email format
        if not EMAIL_REGEX.match(str(email)):
            invalid_emails.append((idx + 1, email))
            continue

        lead = {"email": email}

        # Add optional fields if available
        if "first_name" in df.columns and pd.notna(row.get("first_name")):
            lead["first_name"] = str(row["first_name"])
        if "last_name" in df.columns and pd.notna(row.get("last_name")):
            lead["last_name"] = str(row["last_name"])
        if "company_name" in df.columns and pd.notna(row.get("company_name")):
            lead["company_name"] = str(row["company_name"])
        if "phone_number" in df.columns and pd.notna(row.get("phone_number")):
            lead["phone_number"] = str(row["phone_number"])
        if "website" in df.columns and pd.notna(row.get("website")):
            lead["website"] = str(row["website"])

        leads.append(lead)

    # Report invalid emails
    if invalid_emails:
        logger.warning(f"Found {len(invalid_emails)} invalid email(s):")
        for row_num, email in invalid_emails[:5]:  # Show first 5
            logger.warning(f"  Row {row_num}: {email}")
        if len(invalid_emails) > 5:
            logger.warning(f"  ... and {len(invalid_emails) - 5} more")

    if not leads:
        logger.error("No valid leads found after email validation")
        sys.exit(1)

    logger.info(f"Loaded {len(leads)} leads from CSV")

    # Batch leads (max 100 per request)
    total_added = 0
    batches = [leads[i:i + MAX_LEADS_PER_BATCH] for i in range(0, len(leads), MAX_LEADS_PER_BATCH)]

    logger.info(f"Adding leads in {len(batches)} batch(es)...")

    for i, batch in enumerate(batches, 1):
        logger.info(f"  Batch {i}/{len(batches)}: Adding {len(batch)} leads...")

        data = {
            "lead_list": batch,
            "settings": {
                "ignore_global_block_list": False,
                "ignore_unsubscribe_list": False
            }
        }

        response = api_request("POST", f"/campaigns/{campaign_id}/leads", api_key, data)

        # SmartLead returns upload stats
        if isinstance(response, dict):
            added = response.get("leads_uploaded", len(batch))
            duplicates = response.get("duplicates_skipped", 0)
            logger.info(f"    Uploaded: {added}, Duplicates: {duplicates}")
            total_added += added
        else:
            total_added += len(batch)

    logger.info(f"✓ Added {total_added} total leads to campaign")
    return total_added


def main():
    parser = argparse.ArgumentParser(description="Create SmartLead campaign with plain-text emails")
    parser.add_argument("--campaign_name", required=True, help="Campaign name")
    parser.add_argument("--csv_path", required=True, help="Path to CSV file with leads")
    parser.add_argument("--region", required=True, help=f"Region for timezone (options: {', '.join(TIMEZONE_MAP.keys())})")
    parser.add_argument("--schedule_days", required=True, help="Comma-separated days (e.g., 'Monday,Tuesday,Wednesday')")
    parser.add_argument("--schedule_start_hour", type=int, required=True, help="Start hour (0-23)")
    parser.add_argument("--schedule_end_hour", type=int, required=True, help="End hour (0-23)")
    parser.add_argument("--daily_limit", type=int, default=30, help="Daily emails per sender (default: 30)")
    parser.add_argument("--schedule_start_time", help="Campaign start time in ISO format (e.g., '2026-01-20T09:00:00.000Z')")
    parser.add_argument("--sequences_json", help="JSON string with email sequences")
    parser.add_argument("--sequences_file", help="Path to JSON file with email sequences")
    parser.add_argument("--skip_deduplication", action="store_true", help="Skip lead deduplication (use all leads from CSV)")

    args = parser.parse_args()

    # Parse schedule days
    schedule_days = [day.strip() for day in args.schedule_days.split(",")]

    # Load sequences
    if args.sequences_file:
        sequences_path = Path(args.sequences_file)
        if not sequences_path.exists():
            logger.error(f"Sequences file not found: {sequences_path}")
            sys.exit(1)
        with open(sequences_path, 'r') as f:
            sequences_data = json.load(f)
            sequences = sequences_data.get("sequences", [])
    elif args.sequences_json:
        sequences_data = json.loads(args.sequences_json)
        sequences = sequences_data.get("sequences", [])
    else:
        logger.error("Must provide either --sequences_json or --sequences_file")
        sys.exit(1)

    if not sequences:
        logger.error("No email sequences provided")
        sys.exit(1)

    # Validate inputs
    csv_path = Path(args.csv_path)
    validate_inputs(args.region, schedule_days, args.schedule_start_hour, args.schedule_end_hour, csv_path)

    # Step 0: Deduplicate leads against global tracking sheet
    if not args.skip_deduplication:
        logger.info("\n" + "="*80)
        logger.info("LEAD DEDUPLICATION")
        logger.info("="*80)

        # Create temp file for filtered leads in .tmp/ directory
        tmp_dir = Path(__file__).parent.parent / ".tmp"
        tmp_dir.mkdir(exist_ok=True)
        filtered_csv_path = tmp_dir / f"{csv_path.stem}_filtered_{int(time.time())}{csv_path.suffix}"

        dedup_result = check_duplicates(csv_path, filtered_csv_path)

        if dedup_result["new_leads"] == 0:
            logger.error("No new leads after deduplication! All leads have been used in previous campaigns.")
            logger.error("Either provide new leads or use --skip_deduplication flag.")
            sys.exit(1)

        logger.info(f"✓ Deduplication complete: {dedup_result['new_leads']} new leads (removed {dedup_result['duplicates_removed']} duplicates)")

        # Use filtered CSV for campaign
        csv_path = filtered_csv_path
    else:
        logger.info("Skipping deduplication (--skip_deduplication flag set)")

    # Get API key
    api_key = get_api_key()

    logger.info("\n" + "="*80)
    logger.info("SMARTLEAD CAMPAIGN CREATION")
    logger.info("="*80)
    logger.info(f"Campaign: {args.campaign_name}")
    logger.info(f"Region: {args.region} ({TIMEZONE_MAP[args.region]})")
    logger.info(f"Schedule: {', '.join(schedule_days)} {args.schedule_start_hour:02d}:00-{args.schedule_end_hour:02d}:00")
    logger.info(f"Sequences: {len(sequences)} emails")
    logger.info(f"Daily Limit: {args.daily_limit} per sender")
    logger.info("="*80 + "\n")

    # Execute 8-step workflow (steps 1-7 are SmartLead API, step 8 is lead logging)
    campaign_id = create_campaign(args.campaign_name, api_key)
    add_email_sequences(campaign_id, sequences, api_key)
    configure_settings(campaign_id, api_key)
    set_schedule(campaign_id, args.region, schedule_days, args.schedule_start_hour, args.schedule_end_hour, args.daily_limit, api_key, args.schedule_start_time)
    account_ids = get_email_accounts(api_key)
    attach_email_accounts(campaign_id, account_ids, api_key)
    total_leads = load_and_add_leads(campaign_id, csv_path, api_key)

    # Step 8: Log leads to global tracking sheet
    if not args.skip_deduplication:
        logger.info("\nStep 8/8: Logging leads to global tracking sheet...")
        log_result = log_leads(csv_path, args.campaign_name)
        logger.info(f"✓ Logged {log_result['leads_logged']} leads to tracking sheet")
        tracking_sheet_url = log_result['tracking_sheet_url']

        # Cleanup filtered CSV
        if csv_path.exists() and ".tmp" in str(csv_path):
            csv_path.unlink()
            logger.info(f"✓ Cleaned up temporary file: {csv_path.name}")
    else:
        tracking_sheet_url = None

    # Success summary
    campaign_url = f"https://app.smartlead.ai/app/campaigns/{campaign_id}"
    logger.info("\n" + "="*80)
    logger.info("✓ CAMPAIGN CREATED SUCCESSFULLY!")
    logger.info("="*80)
    logger.info(f"Campaign ID: {campaign_id}")
    logger.info(f"Campaign URL: {campaign_url}")
    logger.info(f"Total Leads: {total_leads}")
    logger.info(f"Email Accounts: {len(account_ids)}")
    logger.info(f"Sequences: {len(sequences)}")
    if tracking_sheet_url:
        logger.info(f"Tracking Sheet: {tracking_sheet_url}")
    logger.info("="*80)

    # Return result as JSON
    result = {
        "success": True,
        "campaign_id": campaign_id,
        "campaign_url": campaign_url,
        "total_leads": total_leads,
        "num_accounts": len(account_ids),
        "num_sequences": len(sequences)
    }
    if tracking_sheet_url:
        result["tracking_sheet_url"] = tracking_sheet_url
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
