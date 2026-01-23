#!/usr/bin/env python3
"""
Lead Tracker - Global Lead Deduplication for SmartLead Campaigns

This script manages a global Google Sheet that tracks all leads used across campaigns.
It provides two main functions:
1. Check if leads from a CSV have been used before (deduplication)
2. Log new leads after they're added to a campaign

The tracking sheet stores: first_name, last_name, company_name, email, country, campaign_name, date_added

Usage:
    # Check for duplicates and get filtered CSV
    python3 execution/lead_tracker.py check \
        --csv_path "leads.csv" \
        --output_path "filtered_leads.csv"

    # Log leads after campaign creation
    python3 execution/lead_tracker.py log \
        --csv_path "leads.csv" \
        --campaign_name "Q1 Outreach"

    # Initialize the tracking sheet (first time only)
    python3 execution/lead_tracker.py init
"""

import os
import sys
import json
import argparse
import logging
from datetime import datetime
from pathlib import Path

import pandas as pd
import gspread
from dotenv import load_dotenv
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request

# Load environment variables
load_dotenv()

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger("lead-tracker")

# Constants
TRACKING_SHEET_NAME = "Global List of Used Leads in Cold Email Campaigns"
SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive"
]

# Headers for the tracking sheet
TRACKING_HEADERS = [
    "email",
    "first_name",
    "last_name",
    "company_name",
    "country",
    "campaign_name",
    "date_added"
]


def get_credentials():
    """Get OAuth2 credentials for Google Sheets API."""
    creds = None

    if os.path.exists('token.json'):
        try:
            with open('token.json', 'r') as token:
                token_data = json.load(token)
                creds = Credentials.from_authorized_user_info(token_data, SCOPES)
        except Exception as e:
            logger.error(f"Error loading token: {e}")

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            from google_auth_oauthlib.flow import InstalledAppFlow
            creds_file = os.getenv("GOOGLE_APPLICATION_CREDENTIALS", "credentials.json")
            flow = InstalledAppFlow.from_client_secrets_file(creds_file, SCOPES)
            creds = flow.run_local_server(port=0)

        with open('token.json', 'w') as token:
            token.write(creds.to_json())

    return creds


def get_or_create_tracking_sheet(client: gspread.Client) -> gspread.Spreadsheet:
    """Get existing tracking sheet or create a new one."""
    try:
        # Try to open existing sheet
        sheet = client.open(TRACKING_SHEET_NAME)
        logger.info(f"Opened existing tracking sheet: {TRACKING_SHEET_NAME}")
        return sheet
    except gspread.SpreadsheetNotFound:
        # Create new sheet with headers
        logger.info(f"Creating new tracking sheet: {TRACKING_SHEET_NAME}")
        sheet = client.create(TRACKING_SHEET_NAME)
        worksheet = sheet.get_worksheet(0)
        worksheet.update(values=[TRACKING_HEADERS], range_name='A1')

        # Share with user if email is in env
        user_email = os.getenv("USER_EMAIL")
        if user_email:
            sheet.share(user_email, perm_type='user', role='writer')
            logger.info(f"Shared sheet with {user_email}")

        logger.info(f"Created tracking sheet: {sheet.url}")
        return sheet


def get_existing_emails(worksheet: gspread.Worksheet) -> set:
    """Get all existing email addresses from the tracking sheet."""
    try:
        # Get all values from column A (email column)
        all_values = worksheet.get_all_values()

        if len(all_values) <= 1:
            return set()

        # Extract emails (skip header row)
        emails = {row[0].lower().strip() for row in all_values[1:] if row and row[0]}
        logger.info(f"Found {len(emails)} existing emails in tracking sheet")
        return emails
    except Exception as e:
        logger.error(f"Error fetching existing emails: {e}")
        return set()


def check_duplicates(csv_path: Path, output_path: Path) -> dict:
    """
    Check CSV leads against tracking sheet and output filtered CSV.

    Returns:
        dict with stats: total, duplicates, new_leads
    """
    logger.info(f"Checking duplicates for: {csv_path}")

    # Load CSV
    try:
        df = pd.read_csv(csv_path)
    except Exception as e:
        logger.error(f"Failed to read CSV: {e}")
        sys.exit(1)

    if 'email' not in df.columns:
        logger.error("CSV must have an 'email' column")
        sys.exit(1)

    total_leads = len(df)
    logger.info(f"Loaded {total_leads} leads from CSV")

    # Connect to Google Sheets
    creds = get_credentials()
    client = gspread.authorize(creds)
    sheet = get_or_create_tracking_sheet(client)
    worksheet = sheet.get_worksheet(0)

    # Get existing emails
    existing_emails = get_existing_emails(worksheet)

    # Filter out duplicates
    df['email_lower'] = df['email'].str.lower().str.strip()
    duplicates_mask = df['email_lower'].isin(existing_emails)

    duplicates_df = df[duplicates_mask]
    new_leads_df = df[~duplicates_mask].drop(columns=['email_lower'])

    num_duplicates = len(duplicates_df)
    num_new = len(new_leads_df)

    # Log duplicate emails for reference
    if num_duplicates > 0:
        logger.warning(f"Found {num_duplicates} duplicate lead(s) already used in previous campaigns:")
        for email in duplicates_df['email'].head(10).tolist():
            logger.warning(f"  - {email}")
        if num_duplicates > 10:
            logger.warning(f"  ... and {num_duplicates - 10} more")

    # Save filtered CSV
    if num_new > 0:
        new_leads_df.to_csv(output_path, index=False)
        logger.info(f"Saved {num_new} new leads to: {output_path}")
    else:
        logger.warning("No new leads after deduplication!")
        # Create empty CSV with headers
        new_leads_df.to_csv(output_path, index=False)

    result = {
        "total_in_csv": total_leads,
        "duplicates_removed": num_duplicates,
        "new_leads": num_new,
        "output_path": str(output_path),
        "tracking_sheet_url": sheet.url
    }

    print(json.dumps(result, indent=2))
    return result


def log_leads(csv_path: Path, campaign_name: str) -> dict:
    """
    Log leads from CSV to the tracking sheet after campaign creation.

    Returns:
        dict with stats: logged_count
    """
    logger.info(f"Logging leads from {csv_path} for campaign: {campaign_name}")

    # Load CSV
    try:
        df = pd.read_csv(csv_path)
    except Exception as e:
        logger.error(f"Failed to read CSV: {e}")
        sys.exit(1)

    if 'email' not in df.columns:
        logger.error("CSV must have an 'email' column")
        sys.exit(1)

    # Connect to Google Sheets
    creds = get_credentials()
    client = gspread.authorize(creds)
    sheet = get_or_create_tracking_sheet(client)
    worksheet = sheet.get_worksheet(0)

    # Get existing emails to avoid duplicates
    existing_emails = get_existing_emails(worksheet)

    # Prepare rows to append
    today = datetime.now().strftime("%Y-%m-%d")
    rows_to_add = []

    for _, row in df.iterrows():
        email = str(row.get('email', '')).lower().strip()

        # Skip if already exists
        if email in existing_emails:
            continue

        # Extract country from location or country field
        country = ""
        if 'country' in df.columns and pd.notna(row.get('country')):
            country = str(row['country'])
        elif 'location' in df.columns and pd.notna(row.get('location')):
            # Try to extract country from location string (often format: "City, Country")
            location = str(row['location'])
            if ',' in location:
                country = location.split(',')[-1].strip()
            else:
                country = location

        new_row = [
            email,
            str(row.get('first_name', '')) if pd.notna(row.get('first_name')) else '',
            str(row.get('last_name', '')) if pd.notna(row.get('last_name')) else '',
            str(row.get('company_name', '')) if pd.notna(row.get('company_name')) else '',
            country,
            campaign_name,
            today
        ]
        rows_to_add.append(new_row)

    # Batch append rows
    if rows_to_add:
        logger.info(f"Appending {len(rows_to_add)} new leads to tracking sheet...")

        # Batch in chunks of 500 to avoid API limits
        chunk_size = 500
        for i in range(0, len(rows_to_add), chunk_size):
            chunk = rows_to_add[i:i + chunk_size]
            worksheet.append_rows(chunk, value_input_option='RAW')
            logger.info(f"  Appended rows {i+1}-{i+len(chunk)}")

        logger.info(f"✓ Logged {len(rows_to_add)} leads to tracking sheet")
    else:
        logger.info("No new leads to log (all already tracked)")

    result = {
        "leads_logged": len(rows_to_add),
        "campaign_name": campaign_name,
        "tracking_sheet_url": sheet.url
    }

    print(json.dumps(result, indent=2))
    return result


def init_sheet() -> dict:
    """Initialize the tracking sheet (creates if doesn't exist)."""
    logger.info("Initializing tracking sheet...")

    creds = get_credentials()
    client = gspread.authorize(creds)
    sheet = get_or_create_tracking_sheet(client)

    result = {
        "sheet_name": TRACKING_SHEET_NAME,
        "sheet_url": sheet.url,
        "headers": TRACKING_HEADERS
    }

    logger.info(f"✓ Tracking sheet ready: {sheet.url}")
    print(json.dumps(result, indent=2))
    return result


def main():
    parser = argparse.ArgumentParser(description="Lead Tracker - Global Lead Deduplication")
    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # Check command
    check_parser = subparsers.add_parser("check", help="Check CSV for duplicates and output filtered CSV")
    check_parser.add_argument("--csv_path", required=True, help="Path to input CSV file")
    check_parser.add_argument("--output_path", required=True, help="Path to output filtered CSV")

    # Log command
    log_parser = subparsers.add_parser("log", help="Log leads to tracking sheet after campaign creation")
    log_parser.add_argument("--csv_path", required=True, help="Path to CSV file with leads")
    log_parser.add_argument("--campaign_name", required=True, help="Name of the campaign")

    # Init command
    subparsers.add_parser("init", help="Initialize the tracking sheet")

    args = parser.parse_args()

    if args.command == "check":
        check_duplicates(Path(args.csv_path), Path(args.output_path))
    elif args.command == "log":
        log_leads(Path(args.csv_path), args.campaign_name)
    elif args.command == "init":
        init_sheet()
    else:
        parser.print_help()
        sys.exit(1)


if __name__ == "__main__":
    main()
