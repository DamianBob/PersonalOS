#!/usr/bin/env python3
"""
Remove Column Operation

Removes specified columns from the DataFrame.
Useful for cleaning up temporary helper columns.
"""

import pandas as pd


class RemoveColumnOperation:
    """
    Removes one or more columns from the DataFrame.

    Args:
        columns: List of column names to remove
        description: Human-readable description

    Example config:
        {
            "columns": ["Priority", "TempFlag"]
        }
    """

    def __init__(self, columns, description="Remove columns"):
        # Normalize to list
        if isinstance(columns, list):
            column_list = columns
        elif isinstance(columns, str):
            column_list = [columns]
        else:
            raise ValueError(f"columns must be a list or string, got {type(columns)}")

        # Validate
        if not column_list:
            raise ValueError("columns list cannot be empty")

        # Filter out invalid entries
        valid_columns = []
        for col in column_list:
            if not isinstance(col, str) or not col.strip():
                raise ValueError(f"Invalid column name: {repr(col)}")
            valid_columns.append(col.strip())

        self.columns = valid_columns
        self.description = description

    def execute(self, df, dry_run=False):
        """
        Execute the remove column operation.

        Args:
            df: pandas DataFrame
            dry_run: If True, preview only

        Returns:
            dict with:
                - modified_df: DataFrame with columns removed
                - removed_columns: List of columns that were removed
                - warnings: List of warning messages
        """
        warnings = []
        removed_columns = []

        # Check which columns exist
        for col in self.columns:
            if col not in df.columns:
                warnings.append(f"INFO: Column '{col}' not found, skipping")
            else:
                removed_columns.append(col)

        if not removed_columns:
            warnings.append("INFO: No columns to remove")
            return {
                'modified_df': df.copy(),
                'removed_columns': [],
                'warnings': warnings
            }

        # Create a copy and remove columns
        modified_df = df.copy()
        modified_df = modified_df.drop(columns=removed_columns)

        return {
            'modified_df': modified_df,
            'removed_columns': removed_columns,
            'warnings': warnings
        }
