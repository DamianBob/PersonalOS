#!/usr/bin/env python3
"""
Integration test for the sheet organizer system.
Tests all components working together without requiring Google Sheets API.
"""

import sys
sys.path.insert(0, '/Users/mihaitabobica/Documents/Agentic Workflows')

import pandas as pd
from execution.sheet_operations.delete_operation import DeleteOperation
from execution.sheet_operations.sort_operation import SortOperation

# Create test DataFrame
print("Creating test DataFrame...")
df = pd.DataFrame({
    'Company Name': ['Acme Corp', 'Beta LLC', 'Gamma Inc', 'Delta Corp', 'Epsilon Co'],
    'Email': ['test@acme.com', '', 'info@gamma.com', None, 'contact@epsilon.com'],
    'Job Title': ['Founder', 'Manager', 'Owner & CEO', 'VP Sales', 'Co-Founder'],
    'Revenue': [1000000, 500000, 2000000, 750000, 1500000]
})

print(f"Initial DataFrame ({len(df)} rows):")
print(df)
print()

# Test 1: Delete rows with empty email
print("=" * 60)
print("TEST 1: Delete rows with empty email")
print("=" * 60)

delete_op1 = DeleteOperation(
    conditions=[{'column': 'Email', 'operator': 'is_empty', 'value': None}],
    description="Remove rows with empty email"
)

result1 = delete_op1.execute(df, dry_run=False)
df = result1['remaining_df']

print(f"Deleted: {result1['deleted_count']} rows")
print(f"Remaining: {result1['remaining_count']} rows")
for warning in result1['warnings']:
    print(f"  {warning}")
print()
print(df)
print()

# Test 2: Keep only Founders/Owners (delete non-founders)
print("=" * 60)
print("TEST 2: Keep only Founders/Owners/CEOs")
print("=" * 60)

delete_op2 = DeleteOperation(
    conditions=[{
        'column': 'Job Title',
        'operator': 'not_contains_any',
        'value': ['Founder', 'Owner', 'CEO']
    }],
    description="Keep only Founders/Owners/CEOs"
)

result2 = delete_op2.execute(df, dry_run=False)
df = result2['remaining_df']

print(f"Deleted: {result2['deleted_count']} rows")
print(f"Remaining: {result2['remaining_count']} rows")
for warning in result2['warnings']:
    print(f"  {warning}")
print()
print(df)
print()

# Test 3: Sort by Company Name
print("=" * 60)
print("TEST 3: Sort by Company Name ascending")
print("=" * 60)

sort_op = SortOperation(
    columns=[{'column': 'Company Name', 'ascending': True}],
    description="Sort by Company Name"
)

result3 = sort_op.execute(df, dry_run=False)
df = result3['sorted_df']

print(f"Rows sorted: {result3['rows_sorted']}")
print(f"Sort columns: {result3['sort_columns']}")
print()
print(df)
print()

# Final summary
print("=" * 60)
print("INTEGRATION TEST COMPLETE")
print("=" * 60)
print()
print("Expected final result:")
print("  - 3 rows (all Founders/Co-Founders/Owners)")
print("  - Sorted alphabetically by company")
print("  - No empty emails")
print()
print("Actual final result:")
print(f"  - {len(df)} rows")
print(f"  - Companies: {', '.join(df['Company Name'].tolist())}")
print(f"  - Job Titles: {', '.join(df['Job Title'].tolist())}")
print()

# Verify
assert len(df) == 3, f"Expected 3 rows, got {len(df)}"
assert df.iloc[0]['Company Name'] == 'Acme Corp', "First row should be Acme Corp (sorted)"
assert df.iloc[1]['Company Name'] == 'Epsilon Co', "Second row should be Epsilon Co (sorted)"
assert df.iloc[2]['Company Name'] == 'Gamma Inc', "Third row should be Gamma Inc (sorted)"
assert all('Founder' in title or 'Owner' in title or 'CEO' in title for title in df['Job Title']), \
    "All rows should be Founders/Owners/CEOs"
assert df['Email'].notna().all() and (df['Email'] != '').all(), "All rows should have valid emails"

print("✓ All integration tests passed!")
print()
print("The system is ready to use with Google Sheets.")
