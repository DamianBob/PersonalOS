#!/usr/bin/env python3
"""
Interactive Google Sheet Organizer with Natural Language Support

Asks the user what they want to do before executing any operations.
Supports natural language queries like "remove rows where email is empty".
Prevents accidental data modification by confirming all actions.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from execution.organize_sheet import get_credentials, extract_sheet_id
from execution.nlp_parser import NLPParser
import gspread
import pandas as pd
import json
import tempfile
import subprocess


def print_header(text):
    """Print a formatted header"""
    print(f"\n{'='*60}")
    print(f"  {text}")
    print(f"{'='*60}\n")


def print_section(text):
    """Print a section divider"""
    print(f"\n{'-'*60}")
    print(f"  {text}")
    print(f"{'-'*60}")


def get_user_choice(prompt, options):
    """
    Present options to user and get their choice.

    Args:
        prompt: Question to ask
        options: List of option strings

    Returns:
        Index of chosen option (0-based)
    """
    print(f"\n{prompt}")
    for i, option in enumerate(options, 1):
        print(f"  {i}. {option}")
    print(f"  {len(options) + 1}. Cancel / Go back")

    while True:
        try:
            choice = input(f"\nEnter your choice (1-{len(options) + 1}): ").strip()
            choice_num = int(choice)
            if 1 <= choice_num <= len(options) + 1:
                return choice_num - 1  # Return 0-based index
            else:
                print(f"❌ Please enter a number between 1 and {len(options) + 1}")
        except ValueError:
            print("❌ Please enter a valid number")
        except KeyboardInterrupt:
            print("\n\n❌ Cancelled by user")
            sys.exit(0)


def yes_no_prompt(question):
    """Ask a yes/no question"""
    while True:
        response = input(f"{question} (yes/no): ").strip().lower()
        if response in ['yes', 'y']:
            return True
        elif response in ['no', 'n']:
            return False
        else:
            print("❌ Please answer 'yes' or 'no'")


def get_text_input(prompt, allow_empty=False):
    """Get text input from user"""
    while True:
        value = input(f"{prompt}: ").strip()
        if value or allow_empty:
            return value
        print("❌ This field cannot be empty")


def display_sheet_preview(df, max_rows=10):
    """Display preview of the sheet"""
    print_section("Sheet Preview")
    print(f"Total rows: {len(df)}")
    print(f"Total columns: {len(df.columns)}")
    print(f"\nColumns: {', '.join(df.columns.tolist())}")

    if len(df) > 0:
        print(f"\nFirst {min(max_rows, len(df))} rows:")
        # Show key columns only
        key_cols = []
        for col in ['first name', 'last name', 'email', 'company', 'job title', 'name', 'title']:
            if col in df.columns:
                key_cols.append(col)

        if key_cols:
            preview_df = df[key_cols].head(max_rows)
        else:
            preview_df = df.head(max_rows)

        print(preview_df.to_string(index=False))
    else:
        print("\n⚠️  Sheet is empty!")


def main():
    print_header("Interactive Google Sheet Organizer")

    # Get sheet URL
    sheet_url = get_text_input("\nEnter Google Sheet URL or ID")
    sheet_id = extract_sheet_id(sheet_url)

    # Authenticate and load sheet
    print("\n🔐 Authenticating with Google Sheets...")
    try:
        creds = get_credentials()
        client = gspread.authorize(creds)
        spreadsheet = client.open_by_key(sheet_id)
        print(f"✓ Connected to: \"{spreadsheet.title}\"")
    except Exception as e:
        print(f"\n❌ Error connecting to sheet: {e}")
        sys.exit(1)

    # List worksheets
    worksheets = spreadsheet.worksheets()
    print(f"\n📄 Available worksheets:")
    for i, ws in enumerate(worksheets, 1):
        print(f"  {i}. {ws.title}")

    # Select worksheet
    ws_choice = get_user_choice("\nWhich worksheet do you want to organize?",
                                 [ws.title for ws in worksheets])

    if ws_choice == len(worksheets):  # User chose cancel
        print("\n❌ Cancelled")
        sys.exit(0)

    worksheet = worksheets[ws_choice]
    print(f"\n✓ Selected: \"{worksheet.title}\"")

    # Load data
    print(f"\n📊 Loading data...")
    try:
        all_values = worksheet.get_all_values()
        if not all_values:
            print("\n❌ Worksheet is empty!")
            sys.exit(1)

        headers = all_values[0]
        data_rows = all_values[1:]
        df = pd.DataFrame(data_rows, columns=headers)
        print(f"✓ Loaded {len(df)} rows")
    except Exception as e:
        print(f"\n❌ Error loading data: {e}")
        sys.exit(1)

    # Show preview
    display_sheet_preview(df)

    # Initialize NLP parser with sheet columns
    parser = NLPParser(df.columns.tolist())

    # Main menu
    while True:
        print_header("What would you like to do?")

        operations = [
            "Use natural language (e.g., 'remove rows where email is empty')",
            "Delete rows based on conditions",
            "Sort rows by columns",
            "Move rows to another tab (group)",
            "Archive rows to Archive tab (filter)",
            "Keep only specific rows (inverse delete)",
            "View sheet preview again",
            "Done / Exit"
        ]

        choice = get_user_choice("Choose an operation:", operations)

        if choice == len(operations) - 1:  # Done
            print("\n✅ Exiting...")
            break
        elif choice == len(operations) - 2:  # View preview
            display_sheet_preview(df)
            continue
        elif choice == len(operations):  # Cancel
            print("\n❌ Cancelled")
            break

        # Handle each operation type
        if choice == 0:  # Natural language
            handle_natural_language(parser, df, worksheet, spreadsheet, sheet_id)
        elif choice == 1:  # Delete rows
            handle_delete_operation(parser, df, worksheet, spreadsheet, sheet_id)
        elif choice == 2:  # Sort
            handle_sort_operation(parser, df, worksheet, spreadsheet, sheet_id)
        elif choice == 3:  # Group
            handle_group_operation(parser, df, worksheet, spreadsheet, sheet_id)
        elif choice == 4:  # Filter/Archive
            handle_filter_operation(parser, df, worksheet, spreadsheet, sheet_id)
        elif choice == 5:  # Keep only (inverse delete)
            handle_keep_only_operation(parser, df, worksheet, spreadsheet, sheet_id)


def execute_operation(operation_config, sheet_id, worksheet_name, dry_run=True):
    """
    Execute an operation using the organize_sheet.py script.

    Args:
        operation_config: Dict with operation type and config
        sheet_id: Google Sheet ID
        worksheet_name: Worksheet name
        dry_run: If True, run in preview mode

    Returns:
        subprocess.CompletedProcess result
    """
    # Add order field if not present
    if 'order' not in operation_config:
        operation_config['order'] = 1

    # Create temporary rules file
    rules = {
        "version": "1.0",
        "metadata": {
            "name": "Interactive Operation",
            "description": operation_config.get('description', 'User-generated operation')
        },
        "sheet_config": {
            "create_backup": True,
            "backup_suffix": "_backup_{timestamp}"
        },
        "operations": [operation_config]
    }

    # Write to temp file
    with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
        json.dump(rules, f, indent=2)
        rules_path = f.name

    try:
        # Build command
        cmd = [
            'python3',
            'execution/organize_sheet.py',
            '--sheet_url', sheet_id,
            '--worksheet', worksheet_name,
            '--rules', rules_path
        ]

        if dry_run:
            cmd.append('--dry_run')

        # Execute
        result = subprocess.run(cmd, capture_output=True, text=True)
        return result
    finally:
        # Clean up temp file
        try:
            os.unlink(rules_path)
        except:
            pass


def handle_natural_language(parser, df, worksheet, spreadsheet, sheet_id):
    """Handle natural language query"""
    print_section("Natural Language Operation")
    print("\n💬 Describe what you want to do in plain English.")
    print("\nExamples:")
    print("  • remove rows where email is empty")
    print("  • keep only founders and CEOs")
    print("  • sort by company name")
    print("  • move VPs to Hot Leads tab")
    print("  • archive incomplete leads")

    query = get_text_input("\nWhat do you want to do?")

    # Parse query
    operation = parser.parse_query(query)

    if not operation:
        print("\n❌ Sorry, I couldn't understand that request.")
        print("Try rephrasing or choose a specific operation from the menu.")
        return

    # Show parsed operation
    print_section("Parsed Operation")
    print(f"Operation type: {operation['type']}")
    print(f"Description: {operation['description']}")
    print(f"\nConfiguration:")
    print(json.dumps(operation['config'], indent=2))

    if not yes_no_prompt("\nDoes this look correct?"):
        print("\n❌ Operation cancelled. Try rephrasing your request.")
        return

    # Preview with dry run
    print("\n🔍 Running preview (dry run)...")
    result = execute_operation(operation, sheet_id, worksheet.title, dry_run=True)

    print(result.stdout)
    if result.returncode != 0:
        print(f"\n❌ Error: {result.stderr}")
        return

    # Ask for confirmation
    if not yes_no_prompt("\n✅ Preview complete. Execute this operation?"):
        print("\n❌ Operation cancelled.")
        return

    # Execute
    print("\n⚙️  Executing operation...")
    result = execute_operation(operation, sheet_id, worksheet.title, dry_run=False)

    print(result.stdout)
    if result.returncode == 0:
        print("\n✅ Operation completed successfully!")
    else:
        print(f"\n❌ Error: {result.stderr}")


def handle_delete_operation(parser, df, worksheet, spreadsheet, sheet_id):
    """Guide user through delete operation"""
    print_section("Delete Rows Operation")
    print("\n⚠️  WARNING: This will permanently delete rows from your sheet!")
    print("A backup will be created first.")

    if not yes_no_prompt("\nDo you want to continue?"):
        return

    query = get_text_input("\nDescribe which rows to delete (e.g., 'rows where email is empty')")

    # Try to parse as natural language
    full_query = f"delete {query}" if not query.startswith('delete') else query
    operation = parser.parse_query(full_query)

    if not operation:
        print("\n❌ Couldn't parse your request. Try being more specific.")
        return

    # Show parsed operation
    print(f"\nParsed: {operation['description']}")
    print(json.dumps(operation['config'], indent=2))

    if not yes_no_prompt("\nIs this correct?"):
        return

    # Preview and execute
    print("\n🔍 Running preview...")
    result = execute_operation(operation, sheet_id, worksheet.title, dry_run=True)
    print(result.stdout)

    if result.returncode == 0 and yes_no_prompt("\nExecute?"):
        print("\n⚙️  Executing...")
        result = execute_operation(operation, sheet_id, worksheet.title, dry_run=False)
        print(result.stdout)


def handle_sort_operation(parser, df, worksheet, spreadsheet, sheet_id):
    """Guide user through sort operation"""
    print_section("Sort Rows Operation")

    print("\nAvailable columns:")
    for i, col in enumerate(df.columns.tolist(), 1):
        print(f"  {i}. {col}")

    query = get_text_input("\nDescribe how to sort (e.g., 'sort by company name ascending')")

    full_query = f"sort by {query}" if not query.startswith('sort') else query
    operation = parser.parse_query(full_query)

    if not operation:
        print("\n❌ Couldn't parse your request. Try: 'sort by [column name]'")
        return

    print(f"\nParsed: {operation['description']}")

    if yes_no_prompt("\nExecute?"):
        print("\n⚙️  Executing...")
        result = execute_operation(operation, sheet_id, worksheet.title, dry_run=False)
        print(result.stdout)


def handle_group_operation(parser, df, worksheet, spreadsheet, sheet_id):
    """Guide user through group operation"""
    print_section("Move Rows to Another Tab")

    query = get_text_input("\nDescribe what to move (e.g., 'move VPs to Hot Leads tab')")

    full_query = f"move {query}" if not query.startswith('move') else query
    operation = parser.parse_query(full_query)

    if not operation:
        print("\n❌ Couldn't parse your request. Try: 'move [criteria] to [tab name]'")
        return

    print(f"\nParsed: {operation['description']}")
    print(json.dumps(operation['config'], indent=2))

    if yes_no_prompt("\nExecute?"):
        print("\n⚙️  Executing...")
        result = execute_operation(operation, sheet_id, worksheet.title, dry_run=False)
        print(result.stdout)


def handle_filter_operation(parser, df, worksheet, spreadsheet, sheet_id):
    """Guide user through filter/archive operation"""
    print_section("Archive Rows Operation")

    print("\nThis will move rows to an 'Archive' tab.")

    query = get_text_input("\nDescribe what to archive (e.g., 'archive incomplete leads')")

    full_query = f"archive {query}" if not query.startswith('archive') else query
    operation = parser.parse_query(full_query)

    if not operation:
        print("\n❌ Couldn't parse your request.")
        return

    print(f"\nParsed: {operation['description']}")
    print(json.dumps(operation['config'], indent=2))

    if yes_no_prompt("\nExecute?"):
        print("\n⚙️  Executing...")
        result = execute_operation(operation, sheet_id, worksheet.title, dry_run=False)
        print(result.stdout)


def handle_keep_only_operation(parser, df, worksheet, spreadsheet, sheet_id):
    """Guide user through keep-only operation (inverse delete)"""
    print_section("Keep Only Specific Rows")

    print("\nThis will DELETE all rows that DON'T match your criteria.")
    print("Example: Keep only Founders/CEOs")

    if not yes_no_prompt("\n⚠️  Do you want to continue?"):
        return

    query = get_text_input("\nDescribe what to keep (e.g., 'keep only founders and CEOs')")

    full_query = f"keep only {query}" if not query.startswith('keep') else query
    operation = parser.parse_query(full_query)

    if not operation:
        print("\n❌ Couldn't parse your request.")
        return

    print(f"\nParsed: {operation['description']}")
    print(json.dumps(operation['config'], indent=2))

    # Preview
    print("\n🔍 Running preview...")
    result = execute_operation(operation, sheet_id, worksheet.title, dry_run=True)
    print(result.stdout)

    if result.returncode == 0 and yes_no_prompt("\nExecute?"):
        print("\n⚙️  Executing...")
        result = execute_operation(operation, sheet_id, worksheet.title, dry_run=False)
        print(result.stdout)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n❌ Cancelled by user")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
