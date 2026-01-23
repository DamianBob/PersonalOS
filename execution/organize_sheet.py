#!/usr/bin/env python3
"""
Google Sheet Organization System - Main Orchestrator

Organizes Google Sheet entries with flexible, rule-based operations.
Supports delete, sort, group operations via JSON templates or interactive mode.
"""

import os
import sys
import json
import argparse
import pandas as pd
from datetime import datetime
from dotenv import load_dotenv
import gspread
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request

# Import our components
from execution.utils.backup_manager import BackupManager
from execution.sheet_operations.delete_operation import DeleteOperation
from execution.sheet_operations.sort_operation import SortOperation
from execution.sheet_operations.group_operation import GroupOperation
from execution.sheet_operations.filter_operation import FilterOperation
from execution.sheet_operations.add_column_operation import AddColumnOperation
from execution.sheet_operations.remove_column_operation import RemoveColumnOperation

# Load environment variables
load_dotenv()


def extract_sheet_id(url):
    """
    Extract and validate Google Sheet ID from URL.

    Args:
        url: Google Sheets URL or sheet ID

    Returns:
        str: Validated sheet ID

    Raises:
        ValueError: If sheet ID format is invalid
    """
    import re

    # Extract ID from URL if needed
    if '/d/' in url:
        sheet_id = url.split('/d/')[1].split('/')[0]
    else:
        sheet_id = url

    # Validate format (Google Sheet IDs are 44 characters, alphanumeric + - _)
    if not re.match(r'^[a-zA-Z0-9-_]{44}$', sheet_id):
        raise ValueError(
            f"Invalid Google Sheet ID format: {sheet_id}\n"
            f"Expected 44-character alphanumeric string.\n"
            f"Please provide a valid Google Sheets URL or ID."
        )

    return sheet_id


def get_credentials():
    """
    Get OAuth2 credentials for Google Sheets API.
    Uses token.json if available, otherwise prompts for authorization.
    """
    scopes = [
        'https://www.googleapis.com/auth/spreadsheets',
        'https://www.googleapis.com/auth/drive'
    ]

    creds = None

    # Check if token.json exists
    if os.path.exists('token.json'):
        try:
            with open('token.json', 'r') as token:
                token_data = json.load(token)
                creds = Credentials.from_authorized_user_info(token_data, scopes)
        except Exception as e:
            print(f"Error loading token: {e}")

    # If credentials are invalid or don't exist, get new ones
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            creds_file = os.getenv("GOOGLE_APPLICATION_CREDENTIALS", "credentials.json")
            flow = InstalledAppFlow.from_client_secrets_file(creds_file, scopes)
            creds = flow.run_local_server(port=0)

        # Save credentials for next run
        with open('token.json', 'w') as token:
            token.write(creds.to_json())

    return creds


def validate_sheet_headers(worksheet):
    """
    Validate that first row contains proper headers.

    Args:
        worksheet: gspread worksheet object

    Raises:
        ValueError: If headers are invalid
    """
    first_row = worksheet.row_values(1)

    if not first_row:
        raise ValueError(
            "Sheet appears to be empty (no headers found).\n"
            "Please ensure the sheet has data with headers in the first row."
        )

    # Check for empty header cells
    empty_indices = [i+1 for i, cell in enumerate(first_row) if not str(cell).strip()]
    if empty_indices:
        raise ValueError(
            f"First row contains empty cells in column(s): {empty_indices}\n"
            f"Please ensure all columns have headers in the first row."
        )

    # Check for duplicate headers
    duplicates = [h for h in first_row if first_row.count(h) > 1]
    if duplicates:
        raise ValueError(
            f"Duplicate column headers found: {set(duplicates)}\n"
            f"Each column must have a unique name."
        )


def load_rules_from_file(path):
    """
    Load rules from JSON template file.

    Args:
        path: Path to JSON template file

    Returns:
        dict: Parsed rules configuration
    """
    if not os.path.exists(path):
        raise FileNotFoundError(f"Rules file not found: {path}")

    with open(path, 'r') as f:
        rules = json.load(f)

    # Validate basic structure
    if 'operations' not in rules:
        raise ValueError("Rules file must contain 'operations' key")

    return rules


def validate_rules(rules, df):
    """
    Validate rules against DataFrame.

    Args:
        rules: Rules configuration dict
        df: pandas DataFrame

    Returns:
        List of error messages (empty if valid)
    """
    errors = []

    operations = rules.get('operations', [])
    if not operations:
        errors.append("No operations defined in rules")
        return errors

    df_columns = list(df.columns)
    # Track columns that will be added by add_column operations
    added_columns = []
    removed_columns = []

    for idx, op in enumerate(operations):
        op_type = op.get('type')
        if op_type not in ['delete', 'sort', 'group', 'filter', 'add_column', 'remove_column']:
            errors.append(f"Operation {idx+1}: Invalid type '{op_type}'")
            continue

        # Track add_column operations
        if op_type == 'add_column':
            column_name = op.get('config', {}).get('column_name')
            if column_name:
                added_columns.append(column_name)
            # Validate conditions in add_column rules
            rules_list = op.get('config', {}).get('rules', [])
            for rule in rules_list:
                conditions = rule.get('conditions', [])
                for cond in conditions:
                    col = cond.get('column')
                    available_cols = df_columns + added_columns
                    available_cols = [c for c in available_cols if c not in removed_columns]
                    if col not in available_cols:
                        errors.append(
                            f"Operation {idx+1}: Column '{col}' not found. "
                            f"Available: {', '.join(available_cols)}"
                        )

        # Track remove_column operations
        if op_type == 'remove_column':
            cols_to_remove = op.get('config', {}).get('columns', [])
            removed_columns.extend(cols_to_remove)

        # Validate delete/group/filter operations
        if op_type in ['delete', 'group', 'filter']:
            conditions = op.get('config', {}).get('conditions', [])
            for cond in conditions:
                col = cond.get('column')
                available_cols = df_columns + added_columns
                available_cols = [c for c in available_cols if c not in removed_columns]
                if col not in available_cols:
                    errors.append(
                        f"Operation {idx+1}: Column '{col}' not found. "
                        f"Available: {', '.join(available_cols)}"
                    )

        # Validate sort operations
        if op_type == 'sort':
            columns = op.get('config', {}).get('columns', [])
            for col_config in columns:
                col = col_config.get('column')
                available_cols = df_columns + added_columns
                available_cols = [c for c in available_cols if c not in removed_columns]
                if col not in available_cols:
                    errors.append(
                        f"Operation {idx+1}: Sort column '{col}' not found. "
                        f"Available: {', '.join(available_cols)}"
                    )

    return errors


def execute_operations(df, operations, spreadsheet, worksheet, dry_run=False):
    """
    Execute operations in order.

    Args:
        df: pandas DataFrame
        operations: List of operation configs
        spreadsheet: gspread Spreadsheet object (for group/filter operations)
        worksheet: gspread Worksheet object (source worksheet)
        dry_run: If True, preview only

    Returns:
        dict: Execution report
    """
    results = []
    current_df = df.copy()
    initial_count = len(df)

    # Sort operations by order
    sorted_ops = sorted(operations, key=lambda x: x.get('order', 0))

    for idx, op in enumerate(sorted_ops):
        op_type = op['type']
        config = op.get('config', {})
        description = op.get('description', f"{op_type} operation")

        print(f"\n[{idx+1}/{len(sorted_ops)}] {description}")

        if op_type == 'delete':
            operation = DeleteOperation(
                conditions=config.get('conditions', []),
                logic=config.get('logic', 'AND'),
                description=description
            )
            result = operation.execute(current_df, dry_run)

            # Show warnings
            for warning in result['warnings']:
                print(f"  {warning}")

            print(f"  Deleted: {result['deleted_count']} rows")
            print(f"  Remaining: {result['remaining_count']} rows")

            if not dry_run:
                current_df = result['remaining_df']

            results.append(result)

        elif op_type == 'sort':
            operation = SortOperation(
                columns=config.get('columns', []),
                description=description
            )
            result = operation.execute(current_df, dry_run)

            # Show warnings
            for warning in result['warnings']:
                print(f"  {warning}")

            sort_cols = ', '.join([c['column'] for c in config.get('columns', [])])
            print(f"  Sorted by: {sort_cols}")
            print(f"  Rows: {result['rows_sorted']}")

            if not dry_run:
                current_df = result['sorted_df']

            results.append(result)

        elif op_type == 'group':
            operation = GroupOperation(
                conditions=config.get('conditions', []),
                target_worksheet=config.get('target_worksheet', 'Grouped'),
                logic=config.get('logic', 'AND'),
                create_if_missing=config.get('create_if_missing', True),
                remove_from_source=config.get('remove_from_source', True),
                description=description
            )
            result = operation.execute(current_df, spreadsheet, worksheet, dry_run)

            # Show warnings
            for warning in result['warnings']:
                print(f"  {warning}")

            print(f"  Moved to '{result['target_worksheet_name']}': {result['moved_count']} rows")
            print(f"  Remaining in source: {result['remaining_count']} rows")
            if result['created_new_worksheet']:
                print(f"  Created new worksheet: {result['target_worksheet_name']}")

            if not dry_run:
                current_df = result['remaining_df']

            results.append(result)

        elif op_type == 'filter':
            operation = FilterOperation(
                conditions=config.get('conditions', []),
                logic=config.get('logic', 'AND'),
                archive_worksheet=config.get('archive_worksheet', 'Archive'),
                create_if_missing=config.get('create_if_missing', True),
                description=description
            )
            result = operation.execute(current_df, spreadsheet, worksheet, dry_run)

            # Show warnings
            for warning in result['warnings']:
                print(f"  {warning}")

            print(f"  Archived: {result['moved_count']} rows")
            print(f"  Remaining: {result['remaining_count']} rows")

            if not dry_run:
                current_df = result['remaining_df']

            results.append(result)

        elif op_type == 'add_column':
            operation = AddColumnOperation(
                column_name=config.get('column_name', 'NewColumn'),
                rules=config.get('rules', []),
                default_value=config.get('default_value', ''),
                description=description
            )
            result = operation.execute(current_df, dry_run)

            # Show warnings
            for warning in result['warnings']:
                print(f"  {warning}")

            print(f"  Column added: '{result['column_name']}'")
            print(f"  Rows with non-default values: {result['rows_modified']}/{result['total_rows']}")

            # Always update current_df (even in dry_run) so next operations can see the new column
            current_df = result['modified_df']

            results.append(result)

        elif op_type == 'remove_column':
            operation = RemoveColumnOperation(
                columns=config.get('columns', []),
                description=description
            )
            result = operation.execute(current_df, dry_run)

            # Show warnings
            for warning in result['warnings']:
                print(f"  {warning}")

            if result['removed_columns']:
                cols_removed = ', '.join(result['removed_columns'])
                print(f"  Columns removed: {cols_removed}")
            else:
                print(f"  No columns removed")

            # Always update current_df (even in dry_run) so next operations reflect the column removal
            current_df = result['modified_df']

            results.append(result)

        else:
            print(f"  WARNING: Operation type '{op_type}' not recognized")
            continue

    return {
        'initial_count': initial_count,
        'final_count': len(current_df),
        'final_df': current_df,
        'results': results
    }


def write_to_sheet(spreadsheet, worksheet, df):
    """
    Write DataFrame to Google Sheet worksheet.

    Args:
        spreadsheet: gspread Spreadsheet object
        worksheet: gspread Worksheet object
        df: pandas DataFrame to write
    """
    # Clear existing content
    worksheet.clear()

    # Prepare data (header + rows)
    data = [df.columns.tolist()] + df.values.tolist()

    # Write to sheet
    worksheet.update(range_name='A1', values=data)


def main():
    parser = argparse.ArgumentParser(
        description='Organize Google Sheet with rule-based operations'
    )
    parser.add_argument(
        '--sheet_url',
        required=True,
        help='Google Sheet URL or ID'
    )
    parser.add_argument(
        '--worksheet',
        default=None,
        help='Worksheet name (default: first sheet)'
    )
    parser.add_argument(
        '--rules',
        default=None,
        help='Path to JSON rules file'
    )
    parser.add_argument(
        '--interactive',
        action='store_true',
        help='Interactive mode (not yet implemented in Phase 1)'
    )
    parser.add_argument(
        '--dry_run',
        action='store_true',
        help='Preview changes without applying'
    )
    parser.add_argument(
        '--no_backup',
        action='store_true',
        help='Skip backup creation (not recommended)'
    )

    args = parser.parse_args()

    # Validate arguments
    if not args.rules and not args.interactive:
        print("ERROR: Must provide either --rules or --interactive")
        sys.exit(1)

    if args.interactive:
        print("ERROR: Interactive mode not yet implemented (Phase 3)")
        print("Please use --rules to provide a JSON template file")
        sys.exit(1)

    print("=" * 60)
    print("Google Sheet Organizer - Phase 1")
    print("=" * 60)

    # Step 1: Authenticate and load sheet
    print("\n[1/5] Authenticating...")
    creds = get_credentials()
    client = gspread.authorize(creds)

    print("[2/5] Loading sheet...")
    sheet_id = extract_sheet_id(args.sheet_url)
    spreadsheet = client.open_by_key(sheet_id)

    if args.worksheet:
        worksheet = spreadsheet.worksheet(args.worksheet)
    else:
        worksheet = spreadsheet.get_worksheet(0)

    print(f"  Sheet: {spreadsheet.title}")
    print(f"  Worksheet: {worksheet.title}")

    # Validate headers before processing
    print("\n  Validating headers...")
    validate_sheet_headers(worksheet)

    # Load data into DataFrame
    data = worksheet.get_all_records()
    df = pd.DataFrame(data)

    print(f"  Rows: {len(df)}")
    print(f"  Columns: {', '.join(df.columns.tolist())}")

    # Step 2: Load and validate rules
    print("\n[3/5] Loading rules...")
    rules = load_rules_from_file(args.rules)

    metadata = rules.get('metadata', {})
    print(f"  Template: {metadata.get('name', 'Unnamed')}")
    print(f"  Description: {metadata.get('description', 'No description')}")
    print(f"  Operations: {len(rules.get('operations', []))}")

    print("\n  Validating rules...")
    errors = validate_rules(rules, df)
    if errors:
        print("\n  VALIDATION ERRORS:")
        for error in errors:
            print(f"    - {error}")
        sys.exit(1)
    print("  ✓ Rules are valid")

    # Step 3: Create backup (unless disabled or dry run)
    if not args.no_backup and not args.dry_run:
        print("\n[4/5] Creating backup...")
        backup_manager = BackupManager(spreadsheet)
        backup_ws = backup_manager.create_backup(worksheet)
    else:
        if args.dry_run:
            print("\n[4/5] Skipping backup (dry run mode)")
        else:
            print("\n[4/5] Skipping backup (--no_backup flag)")

    # Step 4: Execute operations
    print("\n[5/5] Executing operations...")
    if args.dry_run:
        print("  DRY RUN MODE - No changes will be saved\n")

    start_time = datetime.now()
    report = execute_operations(df, rules['operations'], spreadsheet, worksheet, dry_run=args.dry_run)
    duration = (datetime.now() - start_time).total_seconds()

    # Step 5: Write back to sheet (unless dry run)
    if not args.dry_run:
        print("\nWriting changes to sheet...")
        write_to_sheet(spreadsheet, worksheet, report['final_df'])
        print("✓ Changes saved successfully")

    # Print summary
    print("\n" + "=" * 60)
    print("EXECUTION SUMMARY")
    print("=" * 60)
    print(f"Duration: {duration:.2f}s")
    print(f"Initial rows: {report['initial_count']:,}")
    print(f"Final rows: {report['final_count']:,}")
    print(f"Net change: {report['final_count'] - report['initial_count']:+,} rows")
    print(f"\nSheet URL: {args.sheet_url}")

    if args.dry_run:
        print("\n⚠️  DRY RUN - No changes were saved")
    else:
        print("\n✓ Changes saved successfully")


if __name__ == '__main__':
    main()
