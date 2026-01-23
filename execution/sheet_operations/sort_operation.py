#!/usr/bin/env python3
"""
Sort operation for multi-column sorting.
"""


class SortOperation:
    """Handles multi-column sorting of DataFrame"""

    def __init__(self, columns, description=""):
        """
        Initialize sort operation.

        Args:
            columns: List of dicts, each with:
                - column: Column name to sort by
                - ascending: True for ascending, False for descending
            description: Human-readable description of operation
        """
        self.columns = columns
        self.description = description

    def execute(self, df, dry_run=False):
        """
        Execute sort operation on DataFrame.

        Args:
            df: pandas DataFrame
            dry_run: If True, don't modify DataFrame, just return stats

        Returns:
            dict with:
                - sorted_df: DataFrame after sorting (if not dry_run)
                - rows_sorted: Number of rows sorted
                - sort_columns: List of column names used for sorting
                - warnings: List of warning messages

        EDGE CASES HANDLED:
        - Column doesn't exist (raises ValueError with suggestions)
        - Empty DataFrame (returns as-is)
        - Single row (no sorting needed)
        """
        warnings = []
        rows_sorted = len(df)

        # Validate columns exist
        df_columns = list(df.columns)
        for col_config in self.columns:
            col_name = col_config['column']
            if col_name not in df_columns:
                # Find similar column names
                similar = [
                    col for col in df_columns
                    if col.lower() == col_name.lower() or
                       col_name.lower() in col.lower() or
                       col.lower() in col_name.lower()
                ]

                error_msg = f"Column '{col_name}' not found in DataFrame.\n\n"
                error_msg += f"Available columns:\n"
                for col in df_columns:
                    error_msg += f"  - {col}\n"

                if similar:
                    error_msg += f"\nDid you mean: {', '.join(similar)}?"

                raise ValueError(error_msg)

        # Handle edge cases
        if len(df) == 0:
            warnings.append("INFO: DataFrame is empty, no sorting needed.")
            return {
                'sorted_df': df,
                'rows_sorted': 0,
                'sort_columns': [c['column'] for c in self.columns],
                'warnings': warnings,
                'operation_type': 'sort',
                'description': self.description
            }

        if len(df) == 1:
            warnings.append("INFO: DataFrame has only 1 row, no sorting needed.")
            return {
                'sorted_df': df,
                'rows_sorted': 1,
                'sort_columns': [c['column'] for c in self.columns],
                'warnings': warnings,
                'operation_type': 'sort',
                'description': self.description
            }

        # Perform sort (unless dry run)
        if dry_run:
            sorted_df = df  # Don't modify
        else:
            # Extract column names and ascending flags
            sort_columns = [c['column'] for c in self.columns]
            ascending_flags = [c['ascending'] for c in self.columns]

            # Sort DataFrame
            sorted_df = df.sort_values(
                by=sort_columns,
                ascending=ascending_flags,
                na_position='last'  # Put NaN values at the end
            ).reset_index(drop=True)

        return {
            'sorted_df': sorted_df,
            'rows_sorted': int(rows_sorted),
            'sort_columns': [c['column'] for c in self.columns],
            'warnings': warnings,
            'operation_type': 'sort',
            'description': self.description
        }

    def preview(self, df, limit=5):
        """
        Preview sorted DataFrame.

        Args:
            df: pandas DataFrame
            limit: Max rows to show

        Returns:
            DataFrame showing first N rows after sorting
        """
        result = self.execute(df, dry_run=False)
        sorted_df = result['sorted_df']
        return sorted_df.head(limit)


def sort_dataframe(df, columns, description="", dry_run=False):
    """
    Standalone function to sort DataFrame.

    Args:
        df: pandas DataFrame
        columns: List of column config dicts
        description: Description of operation
        dry_run: If True, preview only

    Returns:
        Result dict from SortOperation.execute()
    """
    operation = SortOperation(columns, description)
    return operation.execute(df, dry_run)
