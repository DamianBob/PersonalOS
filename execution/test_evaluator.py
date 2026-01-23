#!/usr/bin/env python3
"""Test condition evaluator"""

import sys
sys.path.insert(0, '/Users/mihaitabobica/Documents/Agentic Workflows')

import pandas as pd
from execution.rule_engine.evaluator import ConditionEvaluator

# Create test DataFrame
df = pd.DataFrame({
    'Company Name': ['Acme Corp', 'Beta LLC', 'Gamma Inc', 'Delta Corp'],
    'Email': ['test@acme.com', '', 'info@gamma.com', None],
    'Job Title': ['Founder', 'Manager', 'Owner', 'VP Sales'],
    'Revenue': [1000000, 500000, None, 750000]
})

evaluator = ConditionEvaluator(df)

# Test single condition
conditions = [{'column': 'Email', 'operator': 'is_empty', 'value': None}]
mask = evaluator.build_mask(conditions)
assert mask.sum() == 2  # Row 1 (empty string) and Row 3 (None)

# Test AND logic (must match both)
conditions = [
    {'column': 'Email', 'operator': 'is_not_empty', 'value': None},
    {'column': 'Job Title', 'operator': 'contains_any', 'value': ['Founder', 'Owner']}
]
mask = evaluator.build_mask(conditions, logic="AND")
assert mask.sum() == 2  # Rows 0 and 2 (have email AND are Founder/Owner)

# Test OR logic (match either)
conditions = [
    {'column': 'Email', 'operator': 'is_empty', 'value': None},
    {'column': 'Revenue', 'operator': 'greater_than', 'value': 900000}
]
mask = evaluator.build_mask(conditions, logic="OR")
assert mask.sum() == 3  # Rows with empty email OR revenue > 900k

# Test not_contains_any (user's main use case)
conditions = [{'column': 'Job Title', 'operator': 'not_contains_any', 'value': ['Founder', 'Owner']}]
mask = evaluator.build_mask(conditions)
assert mask.sum() == 2  # Manager and VP Sales (not founders)
assert mask[0] == False  # Founder - keep
assert mask[1] == True   # Manager - delete
assert mask[2] == False  # Owner - keep
assert mask[3] == True   # VP Sales - delete

# Test column not found error
try:
    conditions = [{'column': 'Invalid Column', 'operator': 'is_empty', 'value': None}]
    evaluator.build_mask(conditions)
    assert False, "Should have raised ValueError"
except ValueError as e:
    assert "Invalid Column" in str(e)
    assert "Available columns" in str(e)

# Test empty DataFrame
empty_df = pd.DataFrame({'A': [], 'B': []})
empty_evaluator = ConditionEvaluator(empty_df)
mask = empty_evaluator.build_mask([{'column': 'A', 'operator': 'is_empty', 'value': None}])
assert len(mask) == 0

print("✓ All evaluator tests passed!")
