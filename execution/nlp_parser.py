#!/usr/bin/env python3
"""
Local NLP Parser for Sheet Operations
Converts natural language queries to operation configs without external APIs.
Uses pattern matching, keyword detection, and rule-based parsing.
"""

import re
from typing import Dict, List, Optional, Any


class NLPParser:
    """
    Parse natural language into structured operation configs.
    No external API dependencies - uses regex and keyword matching.
    """

    # Operator keyword mappings (order matters - more specific first)
    OPERATOR_KEYWORDS = {
        'is_empty': ['is empty', 'is blank', 'is null', 'no', 'missing', 'empty', 'blank'],
        'is_not_empty': ['is not empty', 'is not blank', 'has', 'filled', 'exists', 'present'],
        'in_list': ['is one of', 'one of', 'in'],
        'not_in_list': ['is not one of', 'not one of', 'not in'],
        'not_equals': ['is not', 'not equal', '!=', 'isn\'t', 'not'],
        'equals': ['is', 'equals', 'equal to', '=', '=='],
        'not_contains': ['doesn\'t contain', 'does not contain', 'without'],
        'contains': ['contains', 'includes', 'has'],
        'not_contains_any': ['contains none', 'not any', 'doesn\'t include any'],
        'contains_any': ['contains any', 'includes any'],
        'starts_with': ['starts with', 'begins with'],
        'ends_with': ['ends with', 'finishes with'],
        'greater_equal': ['at least', 'greater or equal', '>='],
        'less_equal': ['at most', 'less or equal', '<='],
        'greater_than': ['greater than', 'more than', '>', 'above'],
        'less_than': ['less than', 'fewer than', '<', 'below'],
    }

    # Job title keywords for decision-maker detection
    DECISION_MAKER_TITLES = [
        'Founder', 'Co-Founder', 'Co Founder',
        'CEO', 'Chief Executive Officer', 'Chief Executive',
        'Owner', 'Co-Owner', 'Co Owner',
        'President', 'Vice President', 'VP', 'V.P.',
        'Director', 'Head of', 'Head',
        'CTO', 'CFO', 'COO', 'CMO', 'CIO', 'CISO',
        'C-Level', 'C Level', 'Executive'
    ]

    def __init__(self, columns: List[str]):
        """
        Initialize parser with available sheet columns.

        Args:
            columns: List of column names from the sheet
        """
        self.columns = [c.lower() for c in columns]
        self.original_columns = columns  # Keep original casing

    def parse_query(self, query: str) -> Optional[Dict[str, Any]]:
        """
        Parse natural language query into operation config.

        Supports advanced patterns:
        - Multi-condition queries: "where email is empty and company is blank"
        - OR logic: "where email is empty or phone is empty"
        - Numeric comparisons: "where revenue greater than 100000"
        - List matching: "where status is one of active, pending, new"

        Args:
            query: Natural language string (e.g., "remove rows where email is empty")

        Returns:
            Dict with operation type and config, or None if can't parse
        """
        query = query.lower().strip()

        # Try to detect operation type (order matters - more specific first)
        if any(kw in query for kw in ['archive', 'move to archive']):
            return self._parse_filter(query)
        elif 'keep only' in query or 'only keep' in query or 'filter to' in query:
            return self._parse_keep_only(query)
        elif 'move' in query and ' to ' in query:
            # "move VPs to Hot Leads" - group operation
            return self._parse_group(query)
        elif any(kw in query for kw in ['delete', 'remove', 'get rid of']):
            return self._parse_delete(query)
        elif any(kw in query for kw in ['sort', 'order by', 'arrange']):
            return self._parse_sort(query)
        else:
            return None

    def _parse_delete(self, query: str) -> Optional[Dict[str, Any]]:
        """Parse delete operation from query"""
        conditions = self._extract_conditions(query)
        if not conditions:
            return None

        return {
            'type': 'delete',
            'description': f'Delete rows based on: {query}',
            'config': {
                'conditions': conditions,
                'logic': 'OR' if ' or ' in query else 'AND'
            }
        }

    def _parse_keep_only(self, query: str) -> Optional[Dict[str, Any]]:
        """
        Parse keep-only operation (inverse delete).
        E.g., "keep only founders and CEOs" -> delete rows NOT containing founder/CEO

        This uses inverted logic: we DELETE rows that DON'T match.
        """
        # Extract conditions WITHOUT inversion first
        temp_conditions = self._extract_conditions_for_keep_only(query)
        if not temp_conditions:
            return None

        return {
            'type': 'delete',
            'description': f'Keep only rows matching: {query}',
            'config': {
                'conditions': temp_conditions,
                'logic': 'AND'  # Use AND to ensure all conditions must NOT match
            }
        }

    def _parse_sort(self, query: str) -> Optional[Dict[str, Any]]:
        """
        Parse sort operation.
        E.g., "sort by company name ascending" or "order by job title"
        """
        # Extract column name
        column = self._extract_column(query)
        if not column:
            return None

        # Detect sort order
        ascending = True
        if any(kw in query for kw in ['descending', 'desc', 'reverse', 'z-a', 'newest first']):
            ascending = False

        return {
            'type': 'sort',
            'description': f'Sort by {column}',
            'config': {
                'columns': [
                    {
                        'column': self._get_original_column_name(column),
                        'ascending': ascending
                    }
                ]
            }
        }

    def _parse_group(self, query: str) -> Optional[Dict[str, Any]]:
        """
        Parse group operation.
        E.g., "move VPs to Hot Leads tab"
        """
        # Extract target worksheet name first
        # Match "to [worksheet name] tab/sheet" or just "to [worksheet name]"
        target_match = re.search(r'to\s+(["\']?)([a-zA-Z0-9\s_-]+?)\1(?:\s+(?:tab|sheet)|$)', query)
        if not target_match:
            return None

        target_worksheet = target_match.group(2).strip()
        # Remove trailing "tab" or "sheet" if captured
        target_worksheet = re.sub(r'\s+(?:tab|sheet)$', '', target_worksheet, flags=re.IGNORECASE).strip()

        # Extract conditions (this will find job titles in "move VPs to...")
        conditions = self._extract_conditions(query)
        if not conditions:
            return None

        return {
            'type': 'group',
            'description': f'Move matching rows to {target_worksheet}',
            'config': {
                'conditions': conditions,
                'logic': 'OR' if ' or ' in query else 'AND',
                'target_worksheet': target_worksheet,
                'create_if_missing': True,
                'remove_from_source': 'keep' not in query  # If "keep" mentioned, don't remove
            }
        }

    def _parse_filter(self, query: str) -> Optional[Dict[str, Any]]:
        """
        Parse filter/archive operation.
        E.g., "archive incomplete leads" or "archive rows where email is empty"
        """
        conditions = self._extract_conditions(query)
        if not conditions:
            return None

        return {
            'type': 'filter',
            'description': f'Archive rows: {query}',
            'config': {
                'conditions': conditions,
                'logic': 'OR' if ' or ' in query else 'AND',
                'archive_worksheet': 'Archive',
                'create_if_missing': True
            }
        }

    def _extract_conditions_for_keep_only(self, query: str) -> List[Dict[str, Any]]:
        """
        Extract conditions for keep-only operations with proper inversion.
        E.g., "keep only founders" -> delete where job title NOT contains_any [Founder]
        """
        conditions = []

        # Extract job title keywords
        titles = self._extract_decision_maker_titles(query)
        if titles and self._fuzzy_match_column('job title'):
            conditions.append({
                'column': self._get_original_column_name(self._fuzzy_match_column('job title')),
                'operator': 'not_contains_any',  # Inverted: delete rows NOT matching
                'value': titles
            })

        return conditions

    def _extract_conditions(self, query: str, invert: bool = False) -> List[Dict[str, Any]]:
        """
        Extract conditions from natural language.

        Args:
            query: Natural language string
            invert: If True, invert the operator logic (for "keep only" operations)

        Returns:
            List of condition dicts
        """
        conditions = []

        # Pattern 1: Enhanced multi-condition extraction
        # Split by "and" / "or" to handle compound conditions
        # First, extract the where clause
        where_match = re.search(r'where\s+(.+?)(?:\s+to\s+|\s*$)', query)
        if where_match:
            where_clause = where_match.group(1).strip()

            # Split by "and" or "or" while preserving the delimiter
            parts = re.split(r'\s+(and|or)\s+', where_clause)

            # Process each condition part
            i = 0
            while i < len(parts):
                part = parts[i].strip()

                # Skip the and/or connectors
                if part.lower() in ['and', 'or']:
                    i += 1
                    continue

                # Try to parse this part as a condition
                cond_match = re.match(r'([a-z\s]+?)\s+(is empty|is not empty|is blank|is null|is not|is one of|is|contains|equals|starts with|ends with|doesn\'t contain|does not contain|greater than|less than|at least|at most|more than|fewer than|above|below)(?:\s+(.+))?$', part)

                if cond_match:
                    column_name = cond_match.group(1).strip()
                    operator_text = cond_match.group(2).strip()
                    value_text = cond_match.group(3).strip() if cond_match.group(3) else None

                    # Find matching column
                    column = self._fuzzy_match_column(column_name)
                    if column:
                        # Map operator text to operator
                        operator = self._map_operator(operator_text, invert)

                        # Parse value if present
                        value = None
                        if value_text and operator not in ['is_empty', 'is_not_empty']:
                            # Don't treat "blank" or "empty" as literal values
                            if value_text not in ['blank', 'empty', 'null', 'none']:
                                value = self._parse_value(value_text)

                                # If value is a list, automatically use in_list operator
                                if isinstance(value, list) and operator == 'equals':
                                    operator = 'in_list'

                        conditions.append({
                            'column': self._get_original_column_name(column),
                            'operator': operator,
                            'value': value
                        })

                i += 1

        # Pattern 2: "move [job titles] to [tab]"
        # E.g., "move VPs to Hot Leads" -> job title contains_any [VP]
        if 'move' in query:
            titles = self._extract_decision_maker_titles(query)
            if titles and self._fuzzy_match_column('job title'):
                conditions.append({
                    'column': self._get_original_column_name(self._fuzzy_match_column('job title')),
                    'operator': 'contains_any',
                    'value': titles
                })

        # Pattern 3: "incomplete" or "invalid" (common shorthand)
        if 'incomplete' in query or 'invalid' in query:
            # Assume incomplete = missing email OR missing company
            # Use a set to avoid duplicates
            seen_columns = set()
            for col_name in ['email', 'company', 'company name']:
                col = self._fuzzy_match_column(col_name)
                if col and col not in seen_columns:
                    seen_columns.add(col)
                    conditions.append({
                        'column': self._get_original_column_name(col),
                        'operator': 'is_empty',
                        'value': None
                    })

        return conditions

    def _extract_column(self, query: str) -> Optional[str]:
        """Extract column name from query"""
        # Common patterns: "by [column]", "on [column]", "[column] column"
        patterns = [
            r'(?:by|on)\s+([a-z\s]+?)(?:\s+ascending|\s+descending|\s+asc|\s+desc|$)',
            r'([a-z\s]+?)\s+column',
        ]

        for pattern in patterns:
            match = re.search(pattern, query)
            if match:
                column_name = match.group(1).strip()
                matched_col = self._fuzzy_match_column(column_name)
                if matched_col:
                    return matched_col

        # Try matching any column name directly
        for col in self.columns:
            if col in query:
                return col

        return None

    def _fuzzy_match_column(self, column_name: str) -> Optional[str]:
        """
        Fuzzy match column name against available columns.
        Handles variations like "email" vs "Email Address"
        """
        column_name = column_name.lower().strip()

        # Exact match
        if column_name in self.columns:
            return column_name

        # Partial match (column contains the search term)
        for col in self.columns:
            if column_name in col or col in column_name:
                return col

        # Common aliases
        aliases = {
            'email': ['email', 'email address', 'e-mail'],
            'company': ['company', 'company name', 'organization'],
            'job title': ['job title', 'title', 'position'],
            'name': ['name', 'full name', 'contact name'],
            'first name': ['first name', 'first', 'fname'],
            'last name': ['last name', 'last', 'lname', 'surname'],
            'phone': ['phone', 'phone number', 'tel', 'telephone'],
        }

        for key, alias_list in aliases.items():
            if column_name in alias_list:
                for col in self.columns:
                    if any(alias in col for alias in alias_list):
                        return col

        return None

    def _get_original_column_name(self, lowercase_col: str) -> str:
        """Get original column name with proper casing"""
        try:
            index = self.columns.index(lowercase_col)
            return self.original_columns[index]
        except (ValueError, IndexError):
            return lowercase_col

    def _map_operator(self, operator_text: str, invert: bool = False) -> str:
        """
        Map natural language operator to system operator.

        Args:
            operator_text: Natural language operator
            invert: If True, invert the operator (for keep-only logic)
        """
        operator_text = operator_text.lower().strip()

        # Find matching operator
        for op_name, keywords in self.OPERATOR_KEYWORDS.items():
            if operator_text in keywords:
                operator = op_name
                break
        else:
            operator = 'equals'  # Default

        # Invert if needed (for keep-only operations)
        if invert:
            inversions = {
                'contains_any': 'not_contains_any',
                'not_contains_any': 'contains_any',
                'equals': 'not_equals',
                'not_equals': 'equals',
                'contains': 'not_contains',
                'not_contains': 'contains',
                'is_empty': 'is_not_empty',
                'is_not_empty': 'is_empty',
            }
            operator = inversions.get(operator, operator)

        return operator

    def _parse_value(self, raw_value: str) -> Any:
        """
        Parse a value string into appropriate type.

        Args:
            raw_value: Raw string value

        Returns:
            Parsed value (str, int, float, or list)
        """
        raw_value = raw_value.strip()

        # Check for list pattern: "one of X, Y, Z" or "X, Y, Z"
        if ',' in raw_value or 'one of' in raw_value.lower():
            # Remove "one of" prefix if present
            list_str = re.sub(r'^one of\s+', '', raw_value, flags=re.IGNORECASE)
            # Split by comma and clean
            items = [item.strip() for item in list_str.split(',')]
            return items

        # Try to parse as number
        try:
            # Check if it's an integer
            if '.' not in raw_value:
                return int(raw_value)
            else:
                return float(raw_value)
        except ValueError:
            # Return as string
            return raw_value

    def _extract_decision_maker_titles(self, query: str) -> List[str]:
        """
        Extract decision-maker job titles from query.
        E.g., "founders and CEOs" -> ["Founder", "CEO"]
        """
        found_titles = []
        query_lower = query.lower()

        for title in self.DECISION_MAKER_TITLES:
            title_lower = title.lower()

            # Check for exact match
            if title_lower in query_lower:
                found_titles.append(title)
                continue

            # Check for plural forms
            # Handle special cases (VPs, CEOs, etc.)
            if title_lower.endswith('s'):
                # Already plural, check without 's'
                singular = title_lower[:-1]
                if singular in query_lower or f"{singular}s" in query_lower:
                    found_titles.append(title)
            else:
                # Add 's' for plural
                if f"{title_lower}s" in query_lower:
                    found_titles.append(title)

        return list(set(found_titles))  # Remove duplicates

    def suggest_query(self, operation_type: str) -> List[str]:
        """
        Suggest example queries for a given operation type.
        Helpful for guiding users.
        """
        suggestions = {
            'delete': [
                'remove rows where email is empty',
                'delete rows where company is blank',
                'remove incomplete leads',
            ],
            'keep_only': [
                'keep only founders and CEOs',
                'only keep VPs and directors',
                'keep only decision makers',
            ],
            'sort': [
                'sort by company name',
                'order by job title descending',
                'sort by last contact date newest first',
            ],
            'group': [
                'move VPs to Hot Leads tab',
                'send founders to High Priority',
                'group CEOs into Decision Makers sheet',
            ],
            'filter': [
                'archive incomplete leads',
                'archive rows where email is empty',
                'move invalid entries to archive',
            ],
        }

        return suggestions.get(operation_type, [])


def test_parser():
    """Test the NLP parser with sample queries"""
    columns = ['First Name', 'Last Name', 'Email', 'Company', 'Job Title', 'Phone', 'Revenue', 'Status']
    parser = NLPParser(columns)

    test_queries = [
        # Basic patterns
        'remove rows where email is empty',
        'keep only founders and CEOs',
        'sort by company name',
        'move VPs to Hot Leads tab',
        'archive incomplete leads',
        'delete rows where company is blank',
        'sort by job title descending',

        # Advanced patterns
        'remove rows where email is empty and company is blank',  # Multi-condition AND
        'delete rows where email is empty or phone is empty',      # Multi-condition OR
        'remove rows where revenue less than 10000',               # Numeric comparison
        'delete rows where status is active',                       # Exact match
        'remove rows where status is one of pending, inactive, archived',  # List matching
    ]

    print("Testing NLP Parser (Basic + Advanced Patterns):\n")
    print("=" * 80)

    for query in test_queries:
        result = parser.parse_query(query)
        print(f"\n📝 Query: {query}")
        if result:
            print(f"✓ Type: {result['type']}")
            print(f"  Description: {result['description']}")
            if result['config'].get('conditions'):
                print(f"  Conditions: {len(result['config']['conditions'])} condition(s)")
                for i, cond in enumerate(result['config']['conditions'], 1):
                    value_str = f" = {cond['value']}" if cond['value'] is not None else ""
                    print(f"    {i}. {cond['column']} {cond['operator']}{value_str}")
            if 'logic' in result['config']:
                print(f"  Logic: {result['config']['logic']}")
        else:
            print(f"✗ Failed to parse")
        print("-" * 80)


if __name__ == '__main__':
    test_parser()
