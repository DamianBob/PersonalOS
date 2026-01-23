#!/usr/bin/env python3
"""
Operator definitions for condition evaluation.
Each operator is a function that takes (cell_value, target_value) and returns bool.
"""

import re
from datetime import datetime, timedelta
from dateutil import parser as date_parser
import pandas as pd


def safe_str(value):
    """Convert value to string, handling None/NaN"""
    if pd.isna(value) or value is None:
        return ""
    return str(value).strip()


def safe_float(value):
    """Convert value to float, return None if invalid"""
    try:
        return float(value)
    except (ValueError, TypeError):
        return None


def parse_date(value):
    """
    Parse date from various formats.

    Handles:
    - ISO format: 2025-12-31
    - US format: 12/31/2025
    - Natural language: "Dec 31, 2025"
    - Timestamps

    Returns datetime or None if unparseable
    """
    if pd.isna(value) or value is None or value == "":
        return None

    try:
        # If already datetime
        if isinstance(value, datetime):
            return value

        # Try pandas to_datetime first (handles timestamps)
        return pd.to_datetime(value)
    except:
        pass

    try:
        # Try dateutil parser (handles natural language)
        return date_parser.parse(str(value))
    except:
        return None


# String Operators
def op_equals(val, target):
    """Case-insensitive exact match"""
    return safe_str(val).lower() == safe_str(target).lower()


def op_not_equals(val, target):
    """Case-insensitive inequality"""
    return safe_str(val).lower() != safe_str(target).lower()


def op_contains(val, target):
    """Case-insensitive substring match"""
    return safe_str(target).lower() in safe_str(val).lower()


def op_not_contains(val, target):
    """Case-insensitive substring non-match"""
    return safe_str(target).lower() not in safe_str(val).lower()


def op_contains_any(val, targets):
    """
    Return True if value contains ANY target from list.

    EDGE CASE: Partial matches count. "Co-Founder" contains "Founder".
    """
    if not isinstance(targets, list):
        targets = [targets]

    val_str = safe_str(val).lower()
    for target in targets:
        if safe_str(target).lower() in val_str:
            return True
    return False


def op_not_contains_any(val, targets):
    """
    Return True if value contains NONE of the targets.

    Use case: "Remove if Job Title does NOT contain Founder or Owner"
    If Job Title is "Manager", this returns True (should be deleted)
    If Job Title is "Founder & CEO", this returns False (should be kept)
    """
    return not op_contains_any(val, targets)


def op_starts_with(val, target):
    """Case-insensitive prefix match"""
    return safe_str(val).lower().startswith(safe_str(target).lower())


def op_ends_with(val, target):
    """Case-insensitive suffix match"""
    return safe_str(val).lower().endswith(safe_str(target).lower())


def op_regex_match(val, pattern):
    """
    Regex pattern match.

    EDGE CASE: Invalid regex patterns should return False, not crash
    """
    try:
        return bool(re.search(pattern, safe_str(val), re.IGNORECASE))
    except re.error:
        print(f"WARNING: Invalid regex pattern: {pattern}")
        return False


# Empty/Null Operators
def op_is_empty(val, _):
    """
    Check if value is empty/null/blank.

    Handles:
    - Python None
    - pandas NaN
    - Empty string ""
    - Whitespace-only strings "   "
    """
    if pd.isna(val) or val is None:
        return True
    val_str = str(val).strip()
    return val_str == "" or val_str.lower() in ["nan", "none", "null", "n/a"]


def op_is_not_empty(val, _):
    """Check if value has content"""
    return not op_is_empty(val, None)


# Numeric Operators
def op_greater_than(val, target):
    """
    Numeric greater-than comparison.

    EDGE CASE: Non-numeric values return False (don't crash)
    """
    val_num = safe_float(val)
    target_num = safe_float(target)
    if val_num is None or target_num is None:
        return False
    return val_num > target_num


def op_less_than(val, target):
    """Numeric less-than comparison"""
    val_num = safe_float(val)
    target_num = safe_float(target)
    if val_num is None or target_num is None:
        return False
    return val_num < target_num


def op_greater_equal(val, target):
    """Numeric greater-or-equal comparison"""
    val_num = safe_float(val)
    target_num = safe_float(target)
    if val_num is None or target_num is None:
        return False
    return val_num >= target_num


def op_less_equal(val, target):
    """Numeric less-or-equal comparison"""
    val_num = safe_float(val)
    target_num = safe_float(target)
    if val_num is None or target_num is None:
        return False
    return val_num <= target_num


def op_between(val, range_values):
    """
    Check if value is between two numbers (inclusive).

    range_values should be [min, max]
    """
    if not isinstance(range_values, list) or len(range_values) != 2:
        return False

    val_num = safe_float(val)
    min_num = safe_float(range_values[0])
    max_num = safe_float(range_values[1])

    if any(x is None for x in [val_num, min_num, max_num]):
        return False

    return min_num <= val_num <= max_num


# Date Operators
def op_older_than_days(val, days):
    """
    Check if date is older than N days from today.

    EDGE CASES:
    - Invalid dates return False (don't crash)
    - Future dates return False
    - Empty dates return False
    """
    date_val = parse_date(val)
    if date_val is None:
        return False

    days_ago = datetime.now() - timedelta(days=int(days))
    return date_val < days_ago


def op_newer_than_days(val, days):
    """Check if date is within last N days"""
    date_val = parse_date(val)
    if date_val is None:
        return False

    days_ago = datetime.now() - timedelta(days=int(days))
    return date_val >= days_ago


def op_between_dates(val, date_range):
    """
    Check if date falls between two dates (inclusive).

    date_range should be [start_date, end_date]

    EDGE CASE: Flexible date parsing - accepts strings or datetime objects
    """
    if not isinstance(date_range, list) or len(date_range) != 2:
        return False

    date_val = parse_date(val)
    start_date = parse_date(date_range[0])
    end_date = parse_date(date_range[1])

    if any(x is None for x in [date_val, start_date, end_date]):
        return False

    return start_date <= date_val <= end_date


def op_date_equals(val, target_date):
    """Check if dates are equal (ignoring time component)"""
    date_val = parse_date(val)
    target = parse_date(target_date)

    if date_val is None or target is None:
        return False

    # Compare only date parts (ignore time)
    return date_val.date() == target.date()


# List Operators
def op_in_list(val, targets):
    """
    Check if value exactly matches any item in list.

    Case-insensitive, whitespace-normalized
    """
    if not isinstance(targets, list):
        targets = [targets]

    val_normalized = safe_str(val).lower()
    return val_normalized in [safe_str(t).lower() for t in targets]


def op_not_in_list(val, targets):
    """Check if value matches none of the items in list"""
    return not op_in_list(val, targets)


# Operator Registry
OPERATORS = {
    # String operators
    "equals": op_equals,
    "not_equals": op_not_equals,
    "contains": op_contains,
    "not_contains": op_not_contains,
    "contains_any": op_contains_any,
    "not_contains_any": op_not_contains_any,
    "starts_with": op_starts_with,
    "ends_with": op_ends_with,
    "regex_match": op_regex_match,

    # Empty/null checks
    "is_empty": op_is_empty,
    "is_not_empty": op_is_not_empty,

    # Numeric operators
    "greater_than": op_greater_than,
    "less_than": op_less_than,
    "greater_equal": op_greater_equal,
    "less_equal": op_less_equal,
    "between": op_between,

    # Date operators
    "older_than_days": op_older_than_days,
    "newer_than_days": op_newer_than_days,
    "between_dates": op_between_dates,
    "date_equals": op_date_equals,

    # List operators
    "in_list": op_in_list,
    "not_in_list": op_not_in_list,
}


def get_operator(name):
    """
    Get operator function by name.

    Raises ValueError if operator doesn't exist.
    """
    if name not in OPERATORS:
        available = ", ".join(sorted(OPERATORS.keys()))
        raise ValueError(
            f"Unknown operator: '{name}'. "
            f"Available operators: {available}"
        )
    return OPERATORS[name]


def list_operators():
    """Return list of all available operator names"""
    return sorted(OPERATORS.keys())
