#!/usr/bin/env python3
"""
Delete operation for removing rows matching conditions.
"""

from execution.rule_engine.evaluator import ConditionEvaluator


class DeleteOperation:
    """Handles deletion of rows based on conditions"""

    # Safety threshold: warn if deleting more than this percentage
    MASS_DELETE_THRESHOLD = 0.95

    def __init__(self, conditions, logic="AND", description=""):
        """
        Initialize delete operation.

        Args:
            conditions: List of condition dicts
            logic: "AND" or "OR"
            description: Human-readable description of operation
        """
        self.conditions = conditions
        self.logic = logic
        self.description = description

    def execute(self, df, dry_run=False):
        """
        Execute delete operation on DataFrame.

        Args:
            df: pandas DataFrame
            dry_run: If True, don't modify DataFrame, just return stats

        Returns:
            dict with:
                - remaining_df: DataFrame after deletion (if not dry_run)
                - deleted_count: Number of rows deleted
                - remaining_count: Number of rows remaining
                - deletion_percentage: Percentage of rows deleted
                - warnings: List of warning messages

        EDGE CASES HANDLED:
        - Mass deletion warning (>95% of rows)
        - Empty result set (all rows deleted)
        - No rows match conditions (0 deleted)
        """
        initial_count = len(df)
        warnings = []

        # Build mask for rows to delete
        evaluator = ConditionEvaluator(df)
        delete_mask = evaluator.build_mask(self.conditions, self.logic)

        deleted_count = delete_mask.sum()
        remaining_count = initial_count - deleted_count
        deletion_percentage = (deleted_count / initial_count) if initial_count > 0 else 0

        # Safety check: mass deletion warning
        if deletion_percentage > self.MASS_DELETE_THRESHOLD:
            warnings.append(
                f"WARNING: This operation will delete {deletion_percentage*100:.1f}% "
                f"of rows ({deleted_count}/{initial_count}). "
                f"Only {remaining_count} rows will remain."
            )

        # Safety check: empty result set
        if remaining_count == 0:
            warnings.append(
                f"WARNING: This operation will delete ALL rows. "
                f"The sheet will be empty after this operation."
            )

        # Info: no rows match
        if deleted_count == 0:
            warnings.append(
                f"INFO: No rows match the deletion conditions. "
                f"No changes will be made."
            )

        # Perform deletion (unless dry run)
        if dry_run:
            remaining_df = df  # Don't modify
        else:
            # Keep rows where delete_mask is False
            remaining_df = df[~delete_mask].reset_index(drop=True)

        return {
            'remaining_df': remaining_df,
            'deleted_count': int(deleted_count),
            'remaining_count': int(remaining_count),
            'deletion_percentage': float(deletion_percentage),
            'warnings': warnings,
            'operation_type': 'delete',
            'description': self.description
        }

    def preview(self, df, limit=5):
        """
        Preview rows that will be deleted.

        Args:
            df: pandas DataFrame
            limit: Max rows to show

        Returns:
            DataFrame of sample rows that will be deleted
        """
        evaluator = ConditionEvaluator(df)
        delete_mask = evaluator.build_mask(self.conditions, self.logic)

        # Get rows that will be deleted
        rows_to_delete = df[delete_mask]
        return rows_to_delete.head(limit)

    def count(self, df):
        """
        Count how many rows will be deleted (without executing).

        Args:
            df: pandas DataFrame

        Returns:
            int: Number of rows that will be deleted
        """
        evaluator = ConditionEvaluator(df)
        delete_mask = evaluator.build_mask(self.conditions, self.logic)
        return int(delete_mask.sum())


def delete_rows(df, conditions, logic="AND", description="", dry_run=False):
    """
    Standalone function to delete rows from DataFrame.

    Args:
        df: pandas DataFrame
        conditions: List of condition dicts
        logic: "AND" or "OR"
        description: Description of operation
        dry_run: If True, preview only

    Returns:
        Result dict from DeleteOperation.execute()
    """
    operation = DeleteOperation(conditions, logic, description)
    return operation.execute(df, dry_run)
