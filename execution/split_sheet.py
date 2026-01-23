#!/usr/bin/env python3
"""
Split a Google Sheet worksheet into multiple new worksheets (tabs) within the same spreadsheet.
Evenly distributes rows across new tabs. Handles sheets with duplicate headers.
"""

import os
import sys
import json
import argparse
import math
from dotenv import load_dotenv
import gspread
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request

# Load environment variables
load_dotenv()


def extract_sheet_id(url):
    """Extract the Google Sheet ID from a URL."""
    if '/d/' in url:
        return url.split('/d/')[1].split('/')[0]
    return url


def get_credentials():
    """Get OAuth2 credentials for Google Sheets API."""
    scopes = [
        'https://www.googleapis.com/auth/spreadsheets',
        'https://www.googleapis.com/auth/drive'
    ]

    creds = None

    if os.path.exists('token.json'):
        try:
            with open('token.json', 'r') as token:
                token_data = json.load(token)
                creds = Credentials.from_authorized_user_info(token_data, scopes)
        except Exception as e:
            print(f"Error loading token: {e}")

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            creds_file = os.getenv("GOOGLE_APPLICATION_CREDENTIALS", "credentials.json")
            flow = InstalledAppFlow.from_client_secrets_file(creds_file, scopes)
            creds = flow.run_local_server(port=0)

        with open('token.json', 'w') as token:
            token.write(creds.to_json())

    return creds


def split_sheet(source_url, num_splits=3):
    """
    Read a Google Sheet worksheet and split it into multiple new worksheets (tabs) within the same spreadsheet.

    Args:
        source_url: Source Google Sheets URL or ID
        num_splits: Number of worksheets to create (default: 3)

    Returns:
        Spreadsheet URL with new worksheets created
    """
    try:
        creds = get_credentials()
        client = gspread.authorize(creds)

        # Open source spreadsheet
        sheet_id = extract_sheet_id(source_url)
        source_spreadsheet = client.open_by_key(sheet_id)
        source_worksheet = source_spreadsheet.sheet1

        # Get all values (including headers)
        all_values = source_worksheet.get_all_values()

        if not all_values or len(all_values) < 2:
            print("Error: Sheet is empty or has no data rows")
            return None

        headers = all_values[0]
        data_rows = all_values[1:]
        total_rows = len(data_rows)
        source_worksheet_title = source_worksheet.title

        print(f"Spreadsheet: {source_spreadsheet.title}")
        print(f"Source worksheet: {source_worksheet_title}")
        print(f"Total data rows: {total_rows}")
        print(f"Headers: {', '.join(headers[:5])}{'...' if len(headers) > 5 else ''}")

        # Calculate rows per split
        rows_per_split = math.ceil(total_rows / num_splits)
        print(f"Rows per split: {rows_per_split}")

        # Create new worksheets within same spreadsheet
        new_worksheet_info = []

        for i in range(num_splits):
            start_idx = i * rows_per_split
            end_idx = min((i + 1) * rows_per_split, total_rows)
            split_data = data_rows[start_idx:end_idx]

            if not split_data:
                print(f"Split {i+1}: No data, skipping")
                continue

            # Create new worksheet (tab) in the same spreadsheet
            new_worksheet_title = f"Split {i+1}/{num_splits}"

            # Check if worksheet with this name already exists
            try:
                existing = source_spreadsheet.worksheet(new_worksheet_title)
                print(f"\nWorksheet '{new_worksheet_title}' already exists, deleting it first...")
                source_spreadsheet.del_worksheet(existing)
            except gspread.exceptions.WorksheetNotFound:
                pass  # Worksheet doesn't exist, which is fine

            # Create new worksheet
            new_worksheet = source_spreadsheet.add_worksheet(
                title=new_worksheet_title,
                rows=len(split_data) + 1,  # +1 for headers
                cols=len(headers)
            )

            # Write headers + data
            all_data = [headers] + split_data
            new_worksheet.update(all_data, 'A1')

            worksheet_url = f"https://docs.google.com/spreadsheets/d/{source_spreadsheet.id}/edit#gid={new_worksheet.id}"
            new_worksheet_info.append({
                'title': new_worksheet_title,
                'rows': len(split_data),
                'url': worksheet_url
            })

            print(f"\nSplit {i+1}/{num_splits} created:")
            print(f"  Worksheet: {new_worksheet_title}")
            print(f"  Rows: {len(split_data)} (source rows {start_idx+1} to {end_idx})")
            print(f"  URL: {worksheet_url}")

        return {
            'spreadsheet_url': f"https://docs.google.com/spreadsheets/d/{source_spreadsheet.id}",
            'worksheets': new_worksheet_info
        }

    except Exception as e:
        print(f"Error splitting sheet: {str(e)}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        return None


def main():
    parser = argparse.ArgumentParser(description="Split a Google Sheet worksheet into multiple new worksheets (tabs)")
    parser.add_argument("--url", required=True, help="Source Google Sheets URL or ID")
    parser.add_argument("--num_splits", type=int, default=3, help="Number of worksheets to create (default: 3)")

    args = parser.parse_args()

    print(f"Splitting worksheet into {args.num_splits} new tabs...\n")

    result = split_sheet(args.url, args.num_splits)

    if result:
        print(f"\n{'='*60}")
        print(f"✓ Successfully created {len(result['worksheets'])} new worksheets")
        print(f"{'='*60}")
        print(f"\nSpreadsheet URL: {result['spreadsheet_url']}")
        print(f"\nNew worksheets:")
        for info in result['worksheets']:
            print(f"  • {info['title']} ({info['rows']} rows)")
            print(f"    {info['url']}")
        return 0
    else:
        print("\n✗ Failed to split sheet")
        return 1


if __name__ == "__main__":
    sys.exit(main())
