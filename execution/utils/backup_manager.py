#!/usr/bin/env python3
"""
Backup manager for creating worksheet backups before modifications.
"""

from datetime import datetime
import time
import gspread
from gspread.exceptions import APIError


class BackupManager:
    """Handles worksheet backup creation and management"""

    MAX_TITLE_LENGTH = 100  # Google Sheets limit
    MAX_RETRIES = 3
    RETRY_DELAY = 2  # seconds

    def __init__(self, spreadsheet):
        """
        Initialize backup manager.

        Args:
            spreadsheet: gspread Spreadsheet object
        """
        self.spreadsheet = spreadsheet

    def create_backup(self, worksheet, suffix="_backup_{timestamp}"):
        """
        Duplicate worksheet with timestamp suffix.

        Args:
            worksheet: gspread Worksheet object to backup
            suffix: Suffix format (can include {timestamp} placeholder)

        Returns:
            gspread Worksheet object (the backup sheet)

        Raises:
            PermissionError: If sheet is read-only
            gspread.exceptions.APIError: If API call fails after retries

        EDGE CASES HANDLED:
        - Name collision: Appends number if backup name exists
        - Title too long: Truncates intelligently
        - API rate limits: Retries with exponential backoff
        - Read-only sheets: Raises clear error
        """
        # Generate backup name
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_name = f"{worksheet.title}{suffix.format(timestamp=timestamp)}"

        # Handle name length limit
        if len(backup_name) > self.MAX_TITLE_LENGTH:
            # Truncate original title, keep suffix
            max_title_len = self.MAX_TITLE_LENGTH - len(suffix.format(timestamp=timestamp))
            truncated_title = worksheet.title[:max_title_len]
            backup_name = f"{truncated_title}{suffix.format(timestamp=timestamp)}"
            print(f"WARNING: Backup name truncated to {self.MAX_TITLE_LENGTH} chars")

        # Handle name collision
        backup_name = self._ensure_unique_name(backup_name)

        # Duplicate worksheet with retries
        for attempt in range(self.MAX_RETRIES):
            try:
                backup_ws = worksheet.duplicate(new_sheet_name=backup_name)
                print(f"✓ Created backup: {backup_name}")
                return backup_ws

            except APIError as e:
                error_msg = str(e).lower()

                # Check if permission error
                if "permission" in error_msg or "forbidden" in error_msg:
                    raise PermissionError(
                        f"Cannot create backup: Sheet appears to be read-only. "
                        f"Ensure you have edit permissions for this spreadsheet."
                    )

                # Check if rate limit error
                if "rate limit" in error_msg or "quota" in error_msg:
                    if attempt < self.MAX_RETRIES - 1:
                        delay = self.RETRY_DELAY * (2 ** attempt)  # Exponential backoff
                        print(f"Rate limit hit, retrying in {delay}s...")
                        time.sleep(delay)
                        continue

                # Unknown error, re-raise
                raise

            except Exception as e:
                # Unexpected error
                raise RuntimeError(
                    f"Failed to create backup after {self.MAX_RETRIES} attempts: {e}"
                )

        # Should not reach here
        raise RuntimeError("Backup creation failed unexpectedly")

    def _ensure_unique_name(self, proposed_name):
        """
        Ensure backup name doesn't collide with existing worksheets.

        If collision detected, appends _2, _3, etc.

        Args:
            proposed_name: Desired backup name

        Returns:
            str: Unique worksheet name
        """
        existing_titles = [ws.title for ws in self.spreadsheet.worksheets()]

        if proposed_name not in existing_titles:
            return proposed_name

        # Name collision - append number
        base_name = proposed_name
        counter = 2

        while True:
            candidate = f"{base_name}_{counter}"

            # Handle length limit
            if len(candidate) > self.MAX_TITLE_LENGTH:
                # Truncate base name to make room for suffix
                suffix_len = len(f"_{counter}")
                base_name = base_name[:self.MAX_TITLE_LENGTH - suffix_len]
                candidate = f"{base_name}_{counter}"

            if candidate not in existing_titles:
                print(f"WARNING: Backup name collision, using: {candidate}")
                return candidate

            counter += 1

            if counter > 100:
                # Safety valve
                raise RuntimeError(
                    f"Cannot find unique backup name after 100 attempts. "
                    f"Manual cleanup may be required."
                )

    def list_backups(self, original_title=None):
        """
        List all backup worksheets.

        Args:
            original_title: If provided, only list backups of this worksheet

        Returns:
            List of worksheet titles that appear to be backups
        """
        all_titles = [ws.title for ws in self.spreadsheet.worksheets()]

        backups = []
        for title in all_titles:
            if "_backup_" in title:
                if original_title is None or title.startswith(original_title):
                    backups.append(title)

        return sorted(backups)

    def delete_backup(self, backup_title):
        """
        Delete a backup worksheet.

        Args:
            backup_title: Title of backup worksheet to delete

        SAFETY: Only deletes if title contains "_backup_"
        """
        if "_backup_" not in backup_title:
            raise ValueError(
                f"Refusing to delete '{backup_title}' - doesn't appear to be a backup. "
                f"Backup worksheets must contain '_backup_' in the name."
            )

        try:
            worksheet = self.spreadsheet.worksheet(backup_title)
            self.spreadsheet.del_worksheet(worksheet)
            print(f"✓ Deleted backup: {backup_title}")
        except gspread.WorksheetNotFound:
            print(f"WARNING: Backup '{backup_title}' not found, may have been already deleted")

    def cleanup_old_backups(self, keep_count=5, original_title=None):
        """
        Delete old backups, keeping only the most recent N.

        Args:
            keep_count: Number of recent backups to keep
            original_title: If provided, only cleanup backups of this worksheet

        Returns:
            int: Number of backups deleted
        """
        backups = self.list_backups(original_title)

        if len(backups) <= keep_count:
            print(f"Only {len(backups)} backup(s), nothing to cleanup")
            return 0

        # Sort backups chronologically (backup names include timestamp)
        backups.sort()

        # Delete oldest backups
        to_delete = backups[:-keep_count]  # Keep last N
        deleted_count = 0

        for backup_title in to_delete:
            self.delete_backup(backup_title)
            deleted_count += 1

        print(f"✓ Cleaned up {deleted_count} old backup(s), kept {keep_count} most recent")
        return deleted_count


# Convenience function
def create_backup(spreadsheet, worksheet, suffix="_backup_{timestamp}"):
    """
    Standalone function to create backup without manager object.

    Args:
        spreadsheet: gspread Spreadsheet object
        worksheet: gspread Worksheet object
        suffix: Backup name suffix

    Returns:
        gspread Worksheet (backup)
    """
    manager = BackupManager(spreadsheet)
    return manager.create_backup(worksheet, suffix)
