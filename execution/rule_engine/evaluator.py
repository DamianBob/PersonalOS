#!/usr/bin/env python3
"""
Condition evaluator for building pandas boolean masks.
"""

import pandas as pd
from execution.rule_engine.operators import get_operator


class ConditionEvaluator:
    """Evaluates conditions against DataFrame to produce boolean masks"""

    def __init__(self, df):
        """
        Initialize evaluator with DataFrame.

        Args:
            df: pandas DataFrame to evaluate against
        """
        self.df = df
        self.columns = list(df.columns)

    def build_mask(self, conditions, logic="AND"):
        """
        Build boolean mask from list of conditions.

        Args:
            conditions: List of condition dicts, each with:
                - column: Column name
                - operator: Operator name (from operators.py)
                - value: Target value (can be None for operators like is_empty)
            logic: "AND" or "OR" - how to combine conditions

        Returns:
            pandas Series of booleans (True = row matches conditions)

        EDGE CASES HANDLED:
        - Empty conditions list -> returns all True (no filtering)
        - Column doesn't exist -> raises ValueError with suggestions
        - Empty DataFrame -> returns empty Series
        - All rows fail -> returns all False (valid, not error)
        """
        if len(self.df) == 0:
            # Empty DataFrame edge case
            return pd.Series([], dtype=bool)

        if not conditions:
            # No conditions = match everything
            return pd.Series([True] * len(self.df))

        # Validate all columns exist before processing
        self._validate_columns(conditions)

        # Build individual masks
        masks = []
        for cond in conditions:
            mask = self._evaluate_condition(cond)
            masks.append(mask)

        # Combine masks with AND or OR logic
        if logic.upper() == "AND":
            # All conditions must be True
            combined = masks[0]
            for mask in masks[1:]:
                combined = combined & mask
        elif logic.upper() == "OR":
            # Any condition can be True
            combined = masks[0]
            for mask in masks[1:]:
                combined = combined | mask
        else:
            raise ValueError(f"Invalid logic: {logic}. Must be 'AND' or 'OR'")

        return combined

    def _validate_columns(self, conditions):
        """
        Validate that all referenced columns exist.

        Raises ValueError with helpful suggestions if column not found.
        """
        for cond in conditions:
            column = cond['column']
            if column not in self.columns:
                # Find similar column names (case-insensitive)
                similar = [
                    col for col in self.columns
                    if col.lower() == column.lower() or
                       column.lower() in col.lower() or
                       col.lower() in column.lower()
                ]

                error_msg = f"Column '{column}' not found in DataFrame.\n\n"
                error_msg += f"Available columns:\n"
                for col in self.columns:
                    error_msg += f"  - {col}\n"

                if similar:
                    error_msg += f"\nDid you mean: {', '.join(similar)}?"

                raise ValueError(error_msg)

    def _evaluate_condition(self, condition):
        """
        Evaluate single condition against DataFrame.

        Args:
            condition: Dict with column, operator, value

        Returns:
            pandas Series of booleans

        EDGE CASE: If operator fails on a row (e.g., numeric comparison on text),
        that row returns False (fail safely, don't crash entire operation)
        """
        column = condition['column']
        operator_name = condition['operator']
        value = condition.get('value')  # May be None for operators like is_empty

        # Get operator function
        operator_func = get_operator(operator_name)

        # Apply operator to each cell in column
        # Use apply with error handling
        def safe_apply(cell_value):
            try:
                return operator_func(cell_value, value)
            except Exception as e:
                # If operator fails on this cell, treat as non-match
                print(f"WARNING: Operator '{operator_name}' failed on value '{cell_value}': {e}")
                return False

        return self.df[column].apply(safe_apply)

    def count_matches(self, conditions, logic="AND"):
        """
        Count how many rows match conditions (preview helper).

        Returns:
            int: Number of rows matching
        """
        mask = self.build_mask(conditions, logic)
        return mask.sum()

    def get_matching_rows(self, conditions, logic="AND", limit=5):
        """
        Get sample rows that match conditions (preview helper).

        Args:
            conditions: List of condition dicts
            logic: "AND" or "OR"
            limit: Max rows to return

        Returns:
            DataFrame: Subset of rows matching conditions
        """
        mask = self.build_mask(conditions, logic)
        matching_df = self.df[mask]
        return matching_df.head(limit)


# Standalone helper function
def evaluate_conditions(df, conditions, logic="AND"):
    """
    Convenience function to evaluate conditions without creating evaluator object.

    Args:
        df: pandas DataFrame
        conditions: List of condition dicts
        logic: "AND" or "OR"

    Returns:
        Boolean pandas Series
    """
    evaluator = ConditionEvaluator(df)
    return evaluator.build_mask(conditions, logic)
