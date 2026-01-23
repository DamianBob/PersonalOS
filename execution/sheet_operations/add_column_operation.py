#!/usr/bin/env python3
"""
Add Column Operation

Adds a new column to the DataFrame and populates it based on conditions.
Useful for creating priority/category columns before sorting.
"""

import pandas as pd
from execution.rule_engine.evaluator import ConditionEvaluator


class AddColumnOperation:
    """
    Adds a new column and populates it based on conditional rules.

    Args:
        column_name: Name of the new column to create
        rules: List of dicts with 'conditions', 'logic', and 'value'
               First matching rule wins
        default_value: Value to use if no rules match
        description: Human-readable description

    Example config:
        {
            "column_name": "Priority",
            "rules": [
                {
                    "conditions": [
                        {"column": "job title", "operator": "contains_any",
                         "value": ["Founder", "CEO", "Owner"]}
                    ],
                    "logic": "AND",
                    "value": "1"
                }
            ],
            "default_value": "2"
        }
    """

    def __init__(self, column_name, rules, default_value="", description="Add column"):
        # Validate column name
        if not column_name or not column_name.strip():
            raise ValueError("Column name cannot be empty or whitespace")

        if len(column_name) > 255:
            raise ValueError(f"Column name too long ({len(column_name)} chars, max 255)")

        # Check for problematic characters
        invalid_chars = ['\n', '\r', '\t', '\0']
        for char in invalid_chars:
            if char in column_name:
                raise ValueError(f"Column name contains invalid character: {repr(char)}")

        self.column_name = column_name.strip()
        self.rules = rules if rules else []
        self.default_value = default_value
        self.description = description

    def execute(self, df, dry_run=False):
        """
        Execute the add column operation.

        Args:
            df: pandas DataFrame
            dry_run: If True, preview only

        Returns:
            dict with:
                - modified_df: DataFrame with new column
                - column_name: Name of added column
                - rows_modified: Number of rows that got non-default values
                - warnings: List of warning messages
        """
        warnings = []

        # Check if column already exists
        if self.column_name in df.columns:
            warnings.append(f"WARNING: Column '{self.column_name}' already exists and will be overwritten")

        # Create a copy to modify
        modified_df = df.copy()

        # Initialize with default value
        modified_df[self.column_name] = self.default_value

        # Warn if no rules defined
        if not self.rules:
            warnings.append(
                f"WARNING: No rules defined for column '{self.column_name}'. "
                f"All rows will have default value '{self.default_value}'"
            )

        # Track how many rows get non-default values
        rows_modified = 0

        # Apply rules in order (first match wins)
        for idx, rule in enumerate(self.rules):
            try:
                # Validate rule structure
                if not isinstance(rule, dict):
                    warnings.append(f"WARNING: Rule {idx+1} is not a dict, skipping")
                    continue

                conditions = rule.get('conditions', [])
                if not isinstance(conditions, list):
                    warnings.append(f"WARNING: Rule {idx+1} conditions not a list, skipping")
                    continue

                logic = rule.get('logic', 'AND')
                value = rule.get('value', '')

                # Build mask for rows matching this rule
                evaluator = ConditionEvaluator(modified_df)
                match_mask = evaluator.build_mask(conditions, logic)

                # Only apply to rows that still have default value (first match wins)
                rows_still_default = modified_df[self.column_name] == self.default_value
                final_mask = match_mask & rows_still_default

                # Set value for matching rows
                modified_df.loc[final_mask, self.column_name] = value
                rows_modified += final_mask.sum()

            except Exception as e:
                warnings.append(f"ERROR: Rule {idx+1} failed: {str(e)}")
                continue  # Skip this rule, don't crash entire operation

        return {
            'modified_df': modified_df,
            'column_name': self.column_name,
            'rows_modified': rows_modified,
            'total_rows': len(df),
            'warnings': warnings
        }
