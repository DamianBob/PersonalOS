#!/usr/bin/env python3
"""
Filter operation for archiving rows (similar to group, but with archive semantics).
"""

from execution.sheet_operations.group_operation import GroupOperation


class FilterOperation(GroupOperation):
    """
    Handles filtering/archiving rows to an Archive worksheet.

    This is a specialized version of GroupOperation with archive-specific defaults.
    """

    def __init__(self, conditions, logic="AND", archive_worksheet="Archive",
                 create_if_missing=True, description=""):
        """
        Initialize filter operation.

        Args:
            conditions: List of condition dicts
            logic: "AND" or "OR"
            archive_worksheet: Name of archive worksheet (default: "Archive")
            create_if_missing: If True, create archive worksheet if it doesn't exist
            description: Human-readable description of operation
        """
        # Filter always removes from source (that's the point of archiving)
        super().__init__(
            conditions=conditions,
            target_worksheet=archive_worksheet,
            logic=logic,
            create_if_missing=create_if_missing,
            remove_from_source=True,  # Always remove when archiving
            description=description or f"Archive to {archive_worksheet}"
        )

    def execute(self, df, spreadsheet, source_worksheet, dry_run=False):
        """
        Execute filter/archive operation.

        Same as GroupOperation.execute but with archive-specific messaging.
        """
        result = super().execute(df, spreadsheet, source_worksheet, dry_run)

        # Update operation type and add archive-specific warnings
        result['operation_type'] = 'filter'

        # Add timestamp to archived rows (if not dry run)
        if not dry_run and result['moved_count'] > 0:
            result['warnings'].append(
                f"INFO: Archived {result['moved_count']} rows to '{self.target_worksheet}'"
            )

        return result


def filter_rows(df, spreadsheet, source_worksheet, conditions,
                archive_worksheet="Archive", logic="AND", create_if_missing=True,
                description="", dry_run=False):
    """
    Standalone function to filter/archive rows.

    Args:
        df: pandas DataFrame
        spreadsheet: gspread Spreadsheet object
        source_worksheet: gspread Worksheet object (source)
        conditions: List of condition dicts
        archive_worksheet: Name of archive worksheet
        logic: "AND" or "OR"
        create_if_missing: Create archive if missing
        description: Description of operation
        dry_run: If True, preview only

    Returns:
        Result dict from FilterOperation.execute()
    """
    operation = FilterOperation(
        conditions, logic, archive_worksheet, create_if_missing, description
    )
    return operation.execute(df, spreadsheet, source_worksheet, dry_run)
