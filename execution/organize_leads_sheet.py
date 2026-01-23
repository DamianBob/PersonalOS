#!/usr/bin/env python3
"""
Organize a Google Sheet with lead data:
- Clean and standardize data
- Add helper columns for segmentation
- Format headers and enable filters
- Create filtered views for key segments
"""

import os
import sys
import json
import argparse
import re
from dotenv import load_dotenv
import gspread
from google.oauth2.credentials import Credentials as UserCredentials
from google.oauth2.service_account import Credentials
from gspread.utils import rowcol_to_a1

# Load environment variables
load_dotenv()

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive"
]

def get_credentials():
    """Load Google credentials (OAuth or Service Account)."""
    creds = None

    if os.path.exists('token.json'):
        creds = UserCredentials.from_authorized_user_file('token.json', SCOPES)

    if creds and creds.expired and creds.refresh_token:
        from google.auth.transport.requests import Request
        try:
            creds.refresh(Request())
        except Exception as e:
            print(f"Error refreshing token: {e}", file=sys.stderr)
            creds = None

    if not creds:
        service_account_file = os.getenv("GOOGLE_APPLICATION_CREDENTIALS", "service_account.json")

        if os.path.exists(service_account_file):
            with open(service_account_file, 'r') as f:
                content = json.load(f)

            if "type" in content and content["type"] == "service_account":
                print("Using Service Account credentials...")
                creds = Credentials.from_service_account_file(service_account_file, scopes=SCOPES)
            elif "installed" in content:
                print("Using OAuth 2.0 Client Credentials...")
                from google_auth_oauthlib.flow import InstalledAppFlow
                flow = InstalledAppFlow.from_client_secrets_file(service_account_file, SCOPES)
                creds = flow.run_local_server(port=0)
                with open('token.json', 'w') as token:
                    token.write(creds.to_json())
        else:
            print(f"Error: Credentials file not found.", file=sys.stderr)
            return None

    return creds

def extract_sheet_id(url):
    """Extract spreadsheet ID from Google Sheets URL."""
    match = re.search(r'/spreadsheets/d/([a-zA-Z0-9-_]+)', url)
    if match:
        return match.group(1)
    return None

def get_location_category(location):
    """Categorize location into major city/region."""
    if not location or location.strip() == '':
        return 'Unknown'

    location_lower = location.lower()

    if 'sydney' in location_lower:
        return 'Sydney'
    elif 'melbourne' in location_lower:
        return 'Melbourne'
    elif 'brisbane' in location_lower:
        return 'Brisbane'
    elif 'perth' in location_lower:
        return 'Perth'
    elif 'adelaide' in location_lower:
        return 'Adelaide'
    elif 'gold coast' in location_lower:
        return 'Gold Coast'
    elif 'australia' in location_lower:
        return 'Australia (Other)'
    else:
        return 'Other'

def get_seniority_level(job_title):
    """Determine seniority level from job title."""
    if not job_title or job_title.strip() == '':
        return 'Unknown'

    title_lower = job_title.lower()

    # C-Level
    if any(keyword in title_lower for keyword in ['ceo', 'chief executive', 'coo', 'cfo', 'cto', 'cmo']):
        return 'C-Level'

    # Founder/Owner
    if any(keyword in title_lower for keyword in ['founder', 'owner', 'co-founder']):
        return 'Founder/Owner'

    # Director/VP
    if any(keyword in title_lower for keyword in ['director', 'vp', 'vice president', 'managing director']):
        return 'Director/VP'

    # Manager
    if 'manager' in title_lower:
        return 'Manager'

    # Coordinator/Specialist
    if any(keyword in title_lower for keyword in ['coordinator', 'specialist', 'lead']):
        return 'Coordinator/Specialist'

    return 'Other'

def normalize_company_size(size_str):
    """Normalize company size ranges."""
    if not size_str or size_str.strip() == '':
        return 'Unknown'

    size_lower = str(size_str).lower()

    if 'myself only' in size_lower or size_lower == '1':
        return 'Solo (1)'
    elif '2-10' in size_lower:
        return 'Micro (2-10)'
    elif '11-50' in size_lower:
        return 'Small (11-50)'
    elif '51-200' in size_lower:
        return 'Medium (51-200)'
    elif '201-500' in size_lower:
        return 'Large (201-500)'
    elif '501-1000' in size_lower or '1001-5000' in size_lower:
        return 'Enterprise (500-5000)'
    elif '5001-10000' in size_lower or '10001+' in size_lower:
        return 'Enterprise (5000+)'

    return 'Unknown'

def organize_sheet(sheet_url):
    """Main function to organize the Google Sheet."""

    # Get credentials
    creds = get_credentials()
    if not creds:
        print("Failed to get credentials")
        return False

    client = gspread.authorize(creds)

    # Open the sheet
    sheet_id = extract_sheet_id(sheet_url)
    if not sheet_id:
        print(f"Could not extract sheet ID from URL: {sheet_url}")
        return False

    try:
        sh = client.open_by_key(sheet_id)
        print(f"Opened sheet: {sh.title}")
        worksheet = sh.get_worksheet(0)

        # Get all data
        all_data = worksheet.get_all_values()
        headers = all_data[0]
        rows = all_data[1:]

        print(f"Found {len(rows)} rows and {len(headers)} columns")

        # Find column indices
        def find_col(header_name):
            try:
                return headers.index(header_name)
            except ValueError:
                return None

        location_idx = find_col('location')
        job_title_idx = find_col('job title')
        company_size_idx = find_col('linkedin employees')
        email_idx = find_col('email')

        # Add new helper columns if they don't exist
        new_columns = ['Location Category', 'Seniority Level', 'Company Size Category', 'Has Email']

        for col_name in new_columns:
            if col_name not in headers:
                headers.append(col_name)

        # Find indices of new columns
        loc_cat_idx = headers.index('Location Category')
        seniority_idx = headers.index('Seniority Level')
        size_cat_idx = headers.index('Company Size Category')
        has_email_idx = headers.index('Has Email')

        # Process each row and add categorization
        processed_rows = []
        for row in rows:
            # Extend row to match header length
            while len(row) < len(headers):
                row.append('')

            # Add categorizations
            if location_idx is not None:
                row[loc_cat_idx] = get_location_category(row[location_idx])

            if job_title_idx is not None:
                row[seniority_idx] = get_seniority_level(row[job_title_idx])

            if company_size_idx is not None:
                row[size_cat_idx] = normalize_company_size(row[company_size_idx])

            if email_idx is not None:
                row[has_email_idx] = 'Yes' if row[email_idx].strip() else 'No'

            processed_rows.append(row)

        # Update the sheet with processed data
        print("Updating sheet with categorized data...")

        # Clear and update
        worksheet.clear()
        all_updated_data = [headers] + processed_rows

        # Resize if needed
        required_rows = len(all_updated_data)
        required_cols = len(headers)
        if required_rows > worksheet.row_count or required_cols > worksheet.col_count:
            worksheet.resize(rows=max(required_rows, worksheet.row_count),
                           cols=max(required_cols, worksheet.col_count))

        worksheet.update('A1', all_updated_data, value_input_option='RAW')

        # Format header row
        print("Formatting header row...")
        worksheet.format('1', {
            'backgroundColor': {'red': 0.2, 'green': 0.2, 'blue': 0.2},
            'textFormat': {'bold': True, 'foregroundColor': {'red': 1, 'green': 1, 'blue': 1}},
            'horizontalAlignment': 'CENTER'
        })

        # Freeze header row
        worksheet.freeze(rows=1)

        # Enable filters
        print("Enabling filters...")
        worksheet.set_basic_filter()

        # Color code the "Has Email" column
        if has_email_idx is not None:
            col_letter = chr(65 + has_email_idx)
            print(f"Applying conditional formatting to column {col_letter}...")

            # This requires the Google Sheets API directly
            # Format cells with "Yes" in green, "No" in light red
            requests = [
                {
                    'addConditionalFormatRule': {
                        'rule': {
                            'ranges': [{
                                'sheetId': worksheet.id,
                                'startRowIndex': 1,
                                'endRowIndex': len(processed_rows) + 1,
                                'startColumnIndex': has_email_idx,
                                'endColumnIndex': has_email_idx + 1
                            }],
                            'booleanRule': {
                                'condition': {
                                    'type': 'TEXT_EQ',
                                    'values': [{'userEnteredValue': 'Yes'}]
                                },
                                'format': {
                                    'backgroundColor': {'red': 0.85, 'green': 0.92, 'blue': 0.83}
                                }
                            }
                        },
                        'index': 0
                    }
                },
                {
                    'addConditionalFormatRule': {
                        'rule': {
                            'ranges': [{
                                'sheetId': worksheet.id,
                                'startRowIndex': 1,
                                'endRowIndex': len(processed_rows) + 1,
                                'startColumnIndex': has_email_idx,
                                'endColumnIndex': has_email_idx + 1
                            }],
                            'booleanRule': {
                                'condition': {
                                    'type': 'TEXT_EQ',
                                    'values': [{'userEnteredValue': 'No'}]
                                },
                                'format': {
                                    'backgroundColor': {'red': 0.96, 'green': 0.80, 'blue': 0.80}
                                }
                            }
                        },
                        'index': 1
                    }
                }
            ]

            sh.batch_update({'requests': requests})

        print(f"\n✅ Sheet organization complete!")
        print(f"📊 Added helper columns: {', '.join(new_columns)}")
        print(f"🎨 Applied formatting and filters")
        print(f"\n🔗 Sheet URL: {sh.url}")

        # Print summary statistics
        print("\n📈 Summary:")
        from collections import Counter

        location_cats = Counter(row[loc_cat_idx] for row in processed_rows)
        print(f"\nLocation breakdown:")
        for loc, count in location_cats.most_common(5):
            print(f"  {loc}: {count}")

        seniority_cats = Counter(row[seniority_idx] for row in processed_rows)
        print(f"\nSeniority breakdown:")
        for sen, count in seniority_cats.most_common():
            print(f"  {sen}: {count}")

        size_cats = Counter(row[size_cat_idx] for row in processed_rows)
        print(f"\nCompany size breakdown:")
        for size, count in sorted(size_cats.items(), key=lambda x: x[1], reverse=True):
            print(f"  {size}: {count}")

        has_email_count = sum(1 for row in processed_rows if row[has_email_idx] == 'Yes')
        print(f"\nLeads with email: {has_email_count}/{len(processed_rows)} ({has_email_count/len(processed_rows)*100:.1f}%)")

        return True

    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        return False

def main():
    parser = argparse.ArgumentParser(description="Organize Google Sheet with lead data")
    parser.add_argument("--url", required=True, help="Google Sheet URL")

    args = parser.parse_args()

    success = organize_sheet(args.url)

    if not success:
        sys.exit(1)

if __name__ == "__main__":
    main()
