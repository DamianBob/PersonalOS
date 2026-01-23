#!/usr/bin/env python3
"""
Add filtered views to a Google Sheet for easy lead segmentation.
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

load_dotenv()

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive"
]

def get_credentials():
    """Load Google credentials."""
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
                creds = Credentials.from_service_account_file(service_account_file, scopes=SCOPES)
            elif "installed" in content:
                from google_auth_oauthlib.flow import InstalledAppFlow
                flow = InstalledAppFlow.from_client_secrets_file(service_account_file, SCOPES)
                creds = flow.run_local_server(port=0)
                with open('token.json', 'w') as token:
                    token.write(creds.to_json())

    return creds

def extract_sheet_id(url):
    """Extract spreadsheet ID from URL."""
    match = re.search(r'/spreadsheets/d/([a-zA-Z0-9-_]+)', url)
    if match:
        return match.group(1)
    return None

def add_filtered_views(sheet_url):
    """Add filtered views for key segments."""

    creds = get_credentials()
    if not creds:
        return False

    client = gspread.authorize(creds)
    sheet_id = extract_sheet_id(sheet_url)

    if not sheet_id:
        print(f"Could not extract sheet ID from URL")
        return False

    try:
        sh = client.open_by_key(sheet_id)
        worksheet = sh.get_worksheet(0)

        # Get headers to find column indices
        headers = worksheet.row_values(1)

        def find_col_idx(header_name):
            try:
                return headers.index(header_name)
            except ValueError:
                return None

        # Find relevant column indices
        loc_cat_idx = find_col_idx('Location Category')
        seniority_idx = find_col_idx('Seniority Level')
        size_cat_idx = find_col_idx('Company Size Category')
        has_email_idx = find_col_idx('Has Email')

        if any(idx is None for idx in [loc_cat_idx, seniority_idx, size_cat_idx, has_email_idx]):
            print("Missing required columns. Run organize_leads_sheet.py first.")
            return False

        # Define filtered views
        views_to_create = [
            {
                'title': 'High-Value: Founders with Emails',
                'filters': [
                    {'column': seniority_idx, 'values': ['Founder/Owner']},
                    {'column': has_email_idx, 'values': ['Yes']}
                ]
            },
            {
                'title': 'Sydney - Founders',
                'filters': [
                    {'column': loc_cat_idx, 'values': ['Sydney']},
                    {'column': seniority_idx, 'values': ['Founder/Owner', 'C-Level']}
                ]
            },
            {
                'title': 'Melbourne - Founders',
                'filters': [
                    {'column': loc_cat_idx, 'values': ['Melbourne']},
                    {'column': seniority_idx, 'values': ['Founder/Owner', 'C-Level']}
                ]
            },
            {
                'title': 'Small Companies (11-50)',
                'filters': [
                    {'column': size_cat_idx, 'values': ['Small (11-50)']}
                ]
            },
            {
                'title': 'All Leads with Emails',
                'filters': [
                    {'column': has_email_idx, 'values': ['Yes']}
                ]
            },
            {
                'title': 'C-Level Decision Makers',
                'filters': [
                    {'column': seniority_idx, 'values': ['C-Level', 'Founder/Owner']}
                ]
            }
        ]

        # Delete existing filter views first
        print("Removing existing filter views...")
        existing_views = sh.list_named_ranges()

        # Get sheet metadata to find filter views
        sheet_metadata = sh.fetch_sheet_metadata()

        # Build requests to create filter views
        requests = []

        # First, delete all existing filter views
        for sheet in sheet_metadata.get('sheets', []):
            filter_views = sheet.get('filterViews', [])
            for fv in filter_views:
                requests.append({
                    'deleteFilterView': {
                        'filterId': fv['filterViewId']
                    }
                })

        if requests:
            sh.batch_update({'requests': requests})
            print(f"Deleted {len(requests)} existing filter view(s)")

        # Now create new filter views
        requests = []

        for view in views_to_create:
            # Build filter criteria - for filter views, criteria is a map of columnId -> filterCriteria
            criteria = {}

            for filter_spec in view['filters']:
                col_idx = filter_spec['column']
                values = filter_spec['values']

                # Each criterion needs a specific structure for filter views
                criteria[str(col_idx)] = {
                    'condition': {
                        'type': 'ONE_OF_LIST',
                        'values': [{'userEnteredValue': v} for v in values]
                    }
                }

            # Create the filter view request
            # Note: Filter views criteria work differently than basic filters
            filter_view_request = {
                'addFilterView': {
                    'filter': {
                        'title': view['title'],
                        'range': {
                            'sheetId': worksheet.id,
                            'startRowIndex': 0,
                            'startColumnIndex': 0,
                            'endColumnIndex': len(headers)
                        },
                        'filterSpecs': [
                            {
                                'columnIndex': filter_spec['column'],
                                'filterCriteria': {
                                    'condition': {
                                        'type': 'ONE_OF_LIST',
                                        'values': [{'userEnteredValue': v} for v in filter_spec['values']]
                                    }
                                }
                            }
                            for filter_spec in view['filters']
                        ]
                    }
                }
            }

            requests.append(filter_view_request)

        # Execute batch update
        if requests:
            print(f"Creating {len(requests)} filtered views...")
            sh.batch_update({'requests': requests})

            print("\n✅ Filtered views created successfully!")
            print("\nAvailable views:")
            for i, view in enumerate(views_to_create, 1):
                print(f"  {i}. {view['title']}")

            print(f"\n🔗 Sheet URL: {sh.url}")
            print("\n💡 Tip: Click the filter icon in the toolbar to switch between views")

        return True

    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        return False

def main():
    parser = argparse.ArgumentParser(description="Add filtered views to organized lead sheet")
    parser.add_argument("--url", required=True, help="Google Sheet URL")

    args = parser.parse_args()

    success = add_filtered_views(args.url)

    if not success:
        sys.exit(1)

if __name__ == "__main__":
    main()
