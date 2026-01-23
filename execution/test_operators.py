#!/usr/bin/env python3
"""Test operators edge cases"""

import sys
sys.path.insert(0, '/Users/mihaitabobica/Documents/Agentic Workflows')

from execution.rule_engine.operators import *
import pandas as pd

# Test not_contains_any (most critical for user's use case)
assert op_not_contains_any("Manager", ["Founder", "Owner"]) == True  # Should delete
assert op_not_contains_any("Founder & CEO", ["Founder", "Owner"]) == False  # Should keep
assert op_not_contains_any("Co-Founder", ["Founder", "Owner"]) == False  # Should keep
assert op_not_contains_any("", ["Founder", "Owner"]) == True  # Empty should delete
assert op_not_contains_any(None, ["Founder", "Owner"]) == True  # None should delete
assert op_not_contains_any("VP of Sales", ["Founder", "Owner", "CEO"]) == True  # Should delete

# Test case insensitivity
assert op_contains_any("FOUNDER", ["founder", "owner"]) == True
assert op_contains_any("founder", ["Founder", "Owner"]) == True

# Test is_empty edge cases
assert op_is_empty(None, None) == True
assert op_is_empty(pd.NA, None) == True
assert op_is_empty("", None) == True
assert op_is_empty("   ", None) == True
assert op_is_empty("N/A", None) == True
assert op_is_empty("actual value", None) == False

# Test numeric with non-numeric values
assert op_greater_than("not a number", 5) == False  # Should not crash
assert op_greater_than("", 5) == False
assert op_greater_than(None, 5) == False
assert op_greater_than(10, 5) == True
assert op_greater_than("10", "5") == True  # String numbers work

# Test date parsing
from datetime import datetime, timedelta
old_date = (datetime.now() - timedelta(days=100)).strftime("%Y-%m-%d")
recent_date = (datetime.now() - timedelta(days=10)).strftime("%Y-%m-%d")

assert op_older_than_days(old_date, 90) == True
assert op_older_than_days(recent_date, 90) == False
assert op_older_than_days("invalid date", 90) == False  # Should not crash
assert op_older_than_days("", 90) == False

print("✓ All operator tests passed!")
