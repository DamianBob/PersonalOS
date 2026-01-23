#!/usr/bin/env python3
"""
Interactive Operation Builders

Helper functions to build JSON rules through user prompts.
Converts user-friendly questions into JSON rule structures.
"""

import json
from typing import List, Dict, Any


def get_user_choice(prompt: str, options: List[str]) -> int:
    """
    Present options to user and get their choice.

    Returns:
        Index of chosen option (0-based), or len(options) for cancel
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
                return choice_num - 1
            else:
                print(f"❌ Please enter a number between 1 and {len(options) + 1}")
        except ValueError:
            print("❌ Please enter a valid number")
        except KeyboardInterrupt:
            return len(options)  # Cancel


def yes_no_prompt(question: str) -> bool:
    """Ask a yes/no question"""
    while True:
        response = input(f"{question} (yes/no): ").strip().lower()
        if response in ['yes', 'y']:
            return True
        elif response in ['no', 'n']:
            return False
        else:
            print("❌ Please answer 'yes' or 'no'")


def get_text_input(prompt: str, allow_empty: bool = False) -> str:
    """Get text input from user"""
    while True:
        value = input(f"{prompt}: ").strip()
        if value or allow_empty:
            return value
        print("❌ This field cannot be empty")


def build_condition_interactive(columns: List[str]) -> Dict[str, Any]:
    """
    Build a single condition interactively.

    Returns:
        Condition dict or None if cancelled
    """
    print("\n" + "="*60)
    print("  BUILD CONDITION")
    print("="*60)

    # Select column
    print("\nAvailable columns:")
    col_choice = get_user_choice("Which column do you want to filter on?", columns)

    if col_choice == len(columns):  # Cancelled
        return None

    column = columns[col_choice]
    print(f"✓ Selected column: {column}")

    # Select operator
    print("\n" + "-"*60)
    operators = [
        ("equals", "Exact match (case-insensitive)"),
        ("not_equals", "Does not match"),
        ("contains", "Contains text"),
        ("not_contains", "Does not contain text"),
        ("contains_any", "Contains ANY from list"),
        ("not_contains_any", "Contains NONE from list"),
        ("starts_with", "Starts with"),
        ("ends_with", "Ends with"),
        ("is_empty", "Is empty/blank"),
        ("is_not_empty", "Has content"),
        ("greater_than", "Greater than (number)"),
        ("less_than", "Less than (number)"),
        ("in_list", "Exactly matches item in list"),
        ("not_in_list", "Doesn't match any item in list")
    ]

    operator_labels = [f"{op[0]} - {op[1]}" for op in operators]
    op_choice = get_user_choice("Which condition do you want?", operator_labels)

    if op_choice == len(operators):  # Cancelled
        return None

    operator = operators[op_choice][0]
    print(f"✓ Selected operator: {operator}")

    # Get value (if needed)
    value = None
    if operator not in ['is_empty', 'is_not_empty']:
        print("\n" + "-"*60)

        if operator in ['contains_any', 'not_contains_any', 'in_list', 'not_in_list']:
            # List of values
            print("Enter values one at a time. Leave blank when done.")
            values = []
            while True:
                val = input(f"Value #{len(values) + 1} (or press Enter to finish): ").strip()
                if not val:
                    if len(values) == 0:
                        print("❌ You must enter at least one value")
                        continue
                    break
                values.append(val)
            value = values
            print(f"✓ Values: {values}")

        elif operator in ['greater_than', 'less_than']:
            # Numeric value
            while True:
                val = input("Enter number: ").strip()
                try:
                    value = float(val)
                    print(f"✓ Value: {value}")
                    break
                except ValueError:
                    print("❌ Please enter a valid number")

        else:
            # Single text value
            value = get_text_input("Enter value")
            print(f"✓ Value: {value}")

    return {
        "column": column,
        "operator": operator,
        "value": value
    }


def build_conditions_interactive(columns: List[str]) -> tuple:
    """
    Build multiple conditions interactively.

    Returns:
        (conditions_list, logic) or (None, None) if cancelled
    """
    conditions = []

    while True:
        condition = build_condition_interactive(columns)

        if condition is None:
            if len(conditions) == 0:
                return None, None  # Cancelled without any conditions
            else:
                break  # Done adding conditions

        conditions.append(condition)
        print(f"\n✅ Condition #{len(conditions)} added!")

        if not yes_no_prompt("\nDo you want to add another condition?"):
            break

    # If multiple conditions, ask about logic
    logic = "AND"
    if len(conditions) > 1:
        print("\n" + "="*60)
        print("  COMBINE CONDITIONS")
        print("="*60)
        print("\nYou have multiple conditions. How should they be combined?")
        print("  AND = Row must match ALL conditions")
        print("  OR  = Row must match ANY condition")

        logic_choice = get_user_choice("Choose logic:", ["AND (all must match)", "OR (any can match)"])

        if logic_choice == 0:
            logic = "AND"
        elif logic_choice == 1:
            logic = "OR"
        else:
            return None, None  # Cancelled

        print(f"✓ Logic: {logic}")

    return conditions, logic


def build_sort_interactive(columns: List[str]) -> List[Dict[str, Any]]:
    """
    Build sort configuration interactively.

    Returns:
        List of sort column configs or None if cancelled
    """
    print("\n" + "="*60)
    print("  BUILD SORT OPERATION")
    print("="*60)

    sort_columns = []

    while True:
        print(f"\nAvailable columns:")
        col_choice = get_user_choice(f"Column #{len(sort_columns) + 1} to sort by:", columns)

        if col_choice == len(columns):  # Cancelled
            if len(sort_columns) == 0:
                return None
            else:
                break

        column = columns[col_choice]

        # Ask ascending/descending
        order_choice = get_user_choice(
            f"Sort '{column}' in which order?",
            ["Ascending (A-Z, 0-9, oldest first)", "Descending (Z-A, 9-0, newest first)"]
        )

        if order_choice == 2:  # Cancelled
            if len(sort_columns) == 0:
                return None
            else:
                break

        ascending = (order_choice == 0)

        sort_columns.append({
            "column": column,
            "ascending": ascending
        })

        print(f"✓ Added: {column} ({'ascending' if ascending else 'descending'})")

        if not yes_no_prompt("\nAdd another sort column?"):
            break

    return sort_columns if len(sort_columns) > 0 else None


def build_delete_operation_interactive(columns: List[str]) -> Dict[str, Any]:
    """Build delete operation interactively"""
    print("\n" + "="*60)
    print("  DELETE ROWS OPERATION")
    print("="*60)
    print("\n⚠️  WARNING: This will PERMANENTLY DELETE rows!")
    print("A backup will be created first.")

    if not yes_no_prompt("\nDo you want to continue?"):
        return None

    conditions, logic = build_conditions_interactive(columns)

    if conditions is None:
        return None

    return {
        "type": "delete",
        "order": 1,
        "description": f"Delete rows matching {len(conditions)} condition(s)",
        "config": {
            "conditions": conditions,
            "logic": logic
        }
    }


def build_sort_operation_interactive(columns: List[str]) -> Dict[str, Any]:
    """Build sort operation interactively"""
    sort_columns = build_sort_interactive(columns)

    if sort_columns is None:
        return None

    return {
        "type": "sort",
        "order": 1,
        "description": f"Sort by {len(sort_columns)} column(s)",
        "config": {
            "columns": sort_columns
        }
    }


def build_group_operation_interactive(columns: List[str]) -> Dict[str, Any]:
    """Build group operation interactively"""
    print("\n" + "="*60)
    print("  MOVE ROWS TO ANOTHER TAB")
    print("="*60)

    target_worksheet = get_text_input("\nWhat should the target tab be named?")

    print(f"\n✓ Target tab: {target_worksheet}")

    conditions, logic = build_conditions_interactive(columns)

    if conditions is None:
        return None

    create_if_missing = yes_no_prompt("\nCreate target tab if it doesn't exist?")
    remove_from_source = yes_no_prompt("\nRemove rows from source tab after moving?")

    return {
        "type": "group",
        "order": 1,
        "description": f"Move rows to '{target_worksheet}'",
        "config": {
            "conditions": conditions,
            "logic": logic,
            "target_worksheet": target_worksheet,
            "create_if_missing": create_if_missing,
            "remove_from_source": remove_from_source
        }
    }


def build_filter_operation_interactive(columns: List[str]) -> Dict[str, Any]:
    """Build filter/archive operation interactively"""
    print("\n" + "="*60)
    print("  ARCHIVE ROWS OPERATION")
    print("="*60)
    print("\nThis will move matching rows to an 'Archive' tab.")
    print("Rows are REMOVED from the source tab.")

    if not yes_no_prompt("\nDo you want to continue?"):
        return None

    conditions, logic = build_conditions_interactive(columns)

    if conditions is None:
        return None

    archive_worksheet = get_text_input("\nArchive tab name", allow_empty=True)
    if not archive_worksheet:
        archive_worksheet = "Archive"

    create_if_missing = yes_no_prompt("\nCreate archive tab if it doesn't exist?")

    return {
        "type": "filter",
        "order": 1,
        "description": f"Archive rows to '{archive_worksheet}'",
        "config": {
            "conditions": conditions,
            "logic": logic,
            "archive_worksheet": archive_worksheet,
            "create_if_missing": create_if_missing
        }
    }


def preview_rules(operations: List[Dict[str, Any]]):
    """Display the generated rules in a readable format"""
    print("\n" + "="*60)
    print("  GENERATED RULES")
    print("="*60)

    for i, op in enumerate(operations, 1):
        print(f"\n[{i}] {op.get('description', op['type'].upper())}")
        print(f"    Type: {op['type']}")

        config = op.get('config', {})

        if 'conditions' in config:
            print(f"    Conditions ({config.get('logic', 'AND')}):")
            for j, cond in enumerate(config['conditions'], 1):
                val_str = f"= {cond['value']}" if cond['value'] is not None else ""
                print(f"      {j}. {cond['column']} {cond['operator']} {val_str}")

        if 'columns' in config and op['type'] == 'sort':
            print(f"    Sort by:")
            for j, col in enumerate(config['columns'], 1):
                direction = "ascending" if col['ascending'] else "descending"
                print(f"      {j}. {col['column']} ({direction})")

        if 'target_worksheet' in config:
            print(f"    Target: {config['target_worksheet']}")

        if 'archive_worksheet' in config:
            print(f"    Archive: {config['archive_worksheet']}")


def save_template(operations: List[Dict[str, Any]], template_name: str):
    """Save operations as a JSON template file"""
    template = {
        "version": "1.0",
        "metadata": {
            "name": template_name,
            "description": f"Generated interactively with {len(operations)} operation(s)"
        },
        "sheet_config": {
            "create_backup": True,
            "backup_suffix": "_backup_{timestamp}"
        },
        "operations": operations
    }

    filename = f"templates/{template_name.lower().replace(' ', '_')}.json"

    with open(filename, 'w') as f:
        json.dump(template, f, indent=2)

    print(f"\n✅ Template saved to: {filename}")
    return filename
