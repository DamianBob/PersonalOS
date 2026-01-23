#!/usr/bin/env python3
"""
Group operation for moving rows to different worksheet tabs.
"""

from execution.rule_engine.evaluator import ConditionEvaluator


class GroupOperation:
    """Handles grouping rows into separate worksheets based on conditions"""

    def __init__(self, conditions, target_worksheet, logic="AND",
                 create_if_missing=True, remove_from_source=True, description=""):
        """
        Initialize group operation.

        Args:
            conditions: List of condition dicts
            target_worksheet: Name of worksheet to move rows to
            logic: "AND" or "OR"
            create_if_missing: If True, create target worksheet if it doesn't exist
            remove_from_source: If True, remove rows from source after moving
            description: Human-readable description of operation
        """
        # Validate target_worksheet name (HIGH #5)
        if not target_worksheet or not isinstance(target_worksheet, str):
            raise ValueError("target_worksheet must be a non-empty string")

        if len(target_worksheet) > 100:
            raise ValueError(f"Worksheet name too long: {len(target_worksheet)} chars (max 100)")

        invalid_chars = ['[', ']', "'", '*', '?', ':', '/', '\\']
        for char in invalid_chars:
            if char in target_worksheet:
                raise ValueError(f"Worksheet name contains invalid character: {char}")

        self.conditions = conditions
        self.target_worksheet = target_worksheet.strip()
        self.logic = logic
        self.create_if_missing = create_if_missing
        self.remove_from_source = remove_from_source
        self.description = description

    def execute(self, df, spreadsheet, source_worksheet, dry_run=False):
        """
        Execute group operation on DataFrame.

        Args:
            df: pandas DataFrame
            spreadsheet: gspread Spreadsheet object
            source_worksheet: gspread Worksheet object (source)
            dry_run: If True, don't modify worksheets, just return stats

        Returns:
            dict with:
                - remaining_df: DataFrame after removing grouped rows (if remove_from_source)
                - grouped_df: DataFrame of rows that were grouped
                - moved_count: Number of rows moved to target
                - remaining_count: Number of rows remaining in source
                - target_worksheet_name: Name of target worksheet
                - created_new_worksheet: Whether target worksheet was created
                - warnings: List of warning messages

        EDGE CASES HANDLED:
        - Target worksheet doesn't exist (create or error based on config)
        - No rows match conditions (0 moved)
        - All rows match (empty source if remove_from_source=True)
        - Target worksheet already has data (append vs overwrite)
        """
        initial_count = len(df)
        warnings = []
        created_new_worksheet = False

        # Build mask for rows to group
        evaluator = ConditionEvaluator(df)
        group_mask = evaluator.build_mask(self.conditions, self.logic)

        moved_count = group_mask.sum()
        remaining_count = initial_count - moved_count if self.remove_from_source else initial_count

        # Get rows to move
        grouped_df = df[group_mask].reset_index(drop=True)
        remaining_df = df[~group_mask].reset_index(drop=True) if self.remove_from_source else df.copy()

        # Info: no rows match
        if moved_count == 0:
            warnings.append(
                f"INFO: No rows match the grouping conditions. "
                f"No rows will be moved to '{self.target_worksheet}'."
            )
            return {
                'remaining_df': remaining_df,
                'grouped_df': grouped_df,
                'moved_count': 0,
                'remaining_count': initial_count,
                'target_worksheet_name': self.target_worksheet,
                'created_new_worksheet': False,
                'warnings': warnings,
                'operation_type': 'group',
                'description': self.description
            }

        # Warning: all rows match
        if moved_count == initial_count and self.remove_from_source:
            warnings.append(
                f"WARNING: All rows match the grouping conditions. "
                f"Source worksheet will be empty after this operation."
            )

        # Handle dry run
        if dry_run:
            return {
                'remaining_df': remaining_df,
                'grouped_df': grouped_df,
                'moved_count': int(moved_count),
                'remaining_count': int(remaining_count),
                'target_worksheet_name': self.target_worksheet,
                'created_new_worksheet': False,
                'warnings': warnings,
                'operation_type': 'group',
                'description': self.description
            }

        # Check if target worksheet exists
        existing_data = None
        try:
            target_ws = spreadsheet.worksheet(self.target_worksheet)
            existing_data = target_ws.get_all_values()  # CRITICAL #1: Fetch once, reuse
            has_data = len(existing_data) > 0

            # CRITICAL #2: Validate column headers match if appending
            if has_data:
                existing_headers = existing_data[0] if existing_data else []
                source_headers = df.columns.tolist()

                if existing_headers != source_headers:
                    raise ValueError(
                        f"Column mismatch between source and target worksheet '{self.target_worksheet}'.\n"
                        f"Source columns: {source_headers}\n"
                        f"Target columns: {existing_headers}\n"
                        f"Cannot safely append rows."
                    )

                warnings.append(
                    f"INFO: Target worksheet '{self.target_worksheet}' already has data. "
                    f"Grouped rows will be appended."
                )

        except ValueError:
            # Re-raise ValueError (column mismatch)
            raise
        except Exception as e:
            # Worksheet doesn't exist or other error (HIGH #4: Specific exception)
            if "not found" in str(e).lower() or "does not exist" in str(e).lower():
                if self.create_if_missing:
                    # Create new worksheet
                    target_ws = spreadsheet.add_worksheet(
                        title=self.target_worksheet,
                        rows=max(1000, moved_count + 100),  # Add some buffer
                        cols=len(df.columns)
                    )
                    created_new_worksheet = True
                    existing_data = []  # New worksheet is empty
                    warnings.append(f"INFO: Created new worksheet '{self.target_worksheet}'")
                else:
                    raise ValueError(
                        f"Target worksheet '{self.target_worksheet}' does not exist. "
                        f"Set create_if_missing=true to create it automatically."
                    )
            else:
                # Some other error
                raise RuntimeError(f"Error accessing worksheet '{self.target_worksheet}': {e}")

        # Write grouped rows to target worksheet
        # Prepare data (header + rows)
        data = [grouped_df.columns.tolist()] + grouped_df.values.tolist()

        # Use cached existing_data (CRITICAL #1: No redundant API call)
        try:
            if existing_data and len(existing_data) > 0:
                # Append rows only (skip header, already validated above)
                start_row = len(existing_data) + 1
                target_ws.update(
                    range_name=f'A{start_row}',
                    values=grouped_df.values.tolist()
                )
            else:
                # Write with header
                target_ws.update(range_name='A1', values=data)
        except Exception as e:
            raise RuntimeError(
                f"Failed to write to target worksheet '{self.target_worksheet}': {e}"
            )

        return {
            'remaining_df': remaining_df,
            'grouped_df': grouped_df,
            'moved_count': int(moved_count),
            'remaining_count': int(remaining_count),
            'target_worksheet_name': self.target_worksheet,
            'created_new_worksheet': created_new_worksheet,
            'warnings': warnings,
            'operation_type': 'group',
            'description': self.description
        }

    def preview(self, df, limit=5):
        """
        Preview rows that will be grouped.

        Args:
            df: pandas DataFrame
            limit: Max rows to show

        Returns:
            DataFrame of sample rows that will be moved
        """
        evaluator = ConditionEvaluator(df)
        group_mask = evaluator.build_mask(self.conditions, self.logic)

        # Get rows that will be grouped
        rows_to_group = df[group_mask]
        return rows_to_group.head(limit)

    def count(self, df):
        """
        Count how many rows will be grouped (without executing).

        Args:
            df: pandas DataFrame

        Returns:
            int: Number of rows that will be moved
        """
        evaluator = ConditionEvaluator(df)
        group_mask = evaluator.build_mask(self.conditions, self.logic)
        return int(group_mask.sum())


def group_rows(df, spreadsheet, source_worksheet, conditions, target_worksheet,
               logic="AND", create_if_missing=True, remove_from_source=True,
               description="", dry_run=False):
    """
    Standalone function to group rows into separate worksheet.

    Args:
        df: pandas DataFrame
        spreadsheet: gspread Spreadsheet object
        source_worksheet: gspread Worksheet object (source)
        conditions: List of condition dicts
        target_worksheet: Name of target worksheet
        logic: "AND" or "OR"
        create_if_missing: Create target if missing
        remove_from_source: Remove from source after moving
        description: Description of operation
        dry_run: If True, preview only

    Returns:
        Result dict from GroupOperation.execute()
    """
    operation = GroupOperation(
        conditions, target_worksheet, logic,
        create_if_missing, remove_from_source, description
    )
    return operation.execute(df, spreadsheet, source_worksheet, dry_run)
