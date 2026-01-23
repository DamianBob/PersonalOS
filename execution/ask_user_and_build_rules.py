#!/usr/bin/env python3
"""
Helper script for agents to ask users what they want and build rules.

This script is meant to be called by AI agents to gather user requirements
and generate JSON rules files interactively.
"""

import sys
import os
import json
import gspread
import pandas as pd

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from execution.organize_sheet import get_credentials, extract_sheet_id


def preview_sheet(sheet_url, worksheet_name=None):
    """
    Connect to sheet and show preview.

    Args:
        sheet_url: Google Sheet URL or ID
        worksheet_name: Optional worksheet name

    Prints preview to stdout for agent to see
    """
    print("🔐 Authenticating...")
    creds = get_credentials()
    client = gspread.authorize(creds)

    sheet_id = extract_sheet_id(sheet_url)
    spreadsheet = client.open_by_key(sheet_id)

    print(f"✓ Connected to: {spreadsheet.title}")

    # List worksheets
    worksheets = spreadsheet.worksheets()
    print(f"\n📄 Available worksheets:")
    for i, ws in enumerate(worksheets, 1):
        print(f"  {i}. {ws.title}")

    # Select worksheet
    if worksheet_name:
        worksheet = spreadsheet.worksheet(worksheet_name)
    else:
        worksheet = worksheets[0]

    print(f"\n✓ Using worksheet: {worksheet.title}")

    # Load data
    all_values = worksheet.get_all_values()
    if not all_values:
        print("\n⚠️  Worksheet is empty!")
        return

    headers = all_values[0]
    data_rows = all_values[1:]

    print(f"\n📊 Sheet Preview:")
    print(f"  Total rows: {len(data_rows)}")
    print(f"  Total columns: {len(headers)}")
    print(f"\n  Columns:")
    for i, col in enumerate(headers, 1):
        print(f"    {i}. {col}")

    # Show first few rows
    if data_rows:
        df = pd.DataFrame(data_rows, columns=headers)

        # Select key columns to display
        key_cols = []
        for col in ['first name', 'last name', 'email', 'company', 'job title', 'name', 'title']:
            if col in headers:
                key_cols.append(col)

        if not key_cols:
            key_cols = headers[:min(5, len(headers))]

        print(f"\n  First 5 rows ({', '.join(key_cols)}):")
        preview_df = df[key_cols].head(5)
        print(preview_df.to_string(index=False))

    print(f"\n✓ Preview complete")


def save_rules_template(operations, filename="/tmp/sheet_rules.json"):
    """
    Save operations as JSON rules template.

    Args:
        operations: List of operation dicts
        filename: Where to save the template

    Returns:
        Path to saved file
    """
    template = {
        "version": "1.0",
        "metadata": {
            "name": "Generated Rules",
            "description": f"Generated interactively with {len(operations)} operation(s)"
        },
        "sheet_config": {
            "create_backup": True,
            "backup_suffix": "_backup_{timestamp}"
        },
        "operations": operations
    }

    with open(filename, 'w') as f:
        json.dump(template, f, indent=2)

    print(f"\n✓ Rules saved to: {filename}")
    return filename


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Preview sheet and help build rules")
    parser.add_argument("sheet_url", help="Google Sheet URL or ID")
    parser.add_argument("--worksheet", help="Worksheet name (optional)")

    args = parser.parse_args()

    preview_sheet(args.sheet_url, args.worksheet)
