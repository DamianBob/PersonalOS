---
tool_id: organize_sheet
name: Organize Google Sheet
description: >
  Organize Google Sheet entries with rule-based delete/sort/group/filter/column operations.
  Interactive workflow with dry-run preview and automatic backups.
parameters:
  - name: sheet_url
    type: string
    required: true
    description: "Google Sheets URL to organize"
    examples:
      - "https://docs.google.com/spreadsheets/d/1ABC..."
execution:
  script: execution/organize_sheet.py
  timeout: 300
  args_template: >
    --sheet_url "{sheet_url}"
    --interactive
output:
  type: url
  pattern: "https://docs\\.google\\.com/spreadsheets/d/[^\\s]+"
  description: "Google Sheet URL (same as input, now organized)"
cost_estimate: "$0 (uses Google Sheets API only)"
telegram_enabled: true
---

# Organize Google Sheet

## ⚠️ CRITICAL: ALWAYS ASK USER FIRST

**BEFORE running ANY operation, you MUST:**

1. **ASK the user what they want to do** - Do NOT assume or guess
2. **SHOW them their data** - Display preview of the sheet
3. **LET them choose the operation** - Delete? Sort? Filter? Group?
4. **BUILD rules interactively** - Ask which columns, which conditions, which values
5. **PREVIEW the changes** - Show what will happen with `--dry_run` first
6. **GET confirmation** - Ask "Do you want to proceed?" before applying

**DO NOT:**
- ❌ Run operations without asking what the user wants
- ❌ Use pre-made templates without user confirmation
- ❌ Skip the interactive questioning process
- ❌ Apply changes without showing a preview first

## Goal

Organize Google Sheet entries with flexible, rule-based operations. Supports delete, sort, group, filter, and column operations via interactive prompts or JSON templates.

## When to Use

- User wants to clean up a Google Sheet (remove invalid entries)
- Need to delete rows based on conditions (e.g., "remove if email is empty")
- Need to keep only specific rows (e.g., "keep only Founders/Owners")
- Need to sort by multiple columns
- Need to move rows to different tabs based on criteria
- **Need to split a worksheet into multiple tabs within the same spreadsheet for email campaigns or batch processing**
- User provides a sheet URL and describes what they want to organize

## Prerequisites

- Google Sheet URL or ID
- OAuth credentials configured (`credentials.json`, `token.json`)
- Python environment with: pandas, gspread, google-auth libraries, python-dateutil

## Workflow (FOLLOW THIS EXACTLY)

### Step 1: Understand What User Wants

**ASK the user:**
- "What Google Sheet do you want to organize?" (get URL)
- "Which worksheet/tab?" (if multiple tabs)
- "What do you want to do with this sheet?"
  - Delete rows?
  - Sort rows?
  - Move rows to another tab?
  - Archive incomplete entries?
  - Keep only specific rows?

### Step 2: Show Data Preview

**RUN this helper script:**
```bash
python3 execution/ask_user_and_build_rules.py \
  "SHEET_URL" \
  [--worksheet "TabName"]
```

**This will display:**
- Total rows
- All column names (numbered for easy selection)
- First 5 rows preview

### Step 3: Build Rules Interactively

**ASK specific questions based on their choice:**

**For DELETE:**
- "Which column should I check?" (show available columns)
- "What condition?" (equals, contains, is_empty, etc.)
- "What value to match?"
- "Any more conditions?" (AND/OR logic)

**For SORT:**
- "Which column to sort by first?"
- "Ascending or descending?"
- "Any secondary sort column?"

**For GROUP/FILTER:**
- "Which rows should be moved/archived?" (build conditions)
- "What should the target tab be named?"
- "Remove from source or keep a copy?"

### Step 4: Preview Changes

**ALWAYS run with `--dry_run` first:**
```bash
python3 execution/organize_sheet.py \
  --sheet_url "URL" \
  --worksheet "TabName" \
  --rules /tmp/generated_rules.json \
  --dry_run
```

**SHOW the user:**
- How many rows will be affected
- What the final result will look like
- Any warnings

### Step 5: Get Confirmation

**ASK:** "Do you want to apply these changes?"

**If YES:** Run without `--dry_run`

**If NO:** Ask what they want to change and go back to Step 3

## Tools/Scripts to Use

**CORRECT SCRIPT (use this one):**
```bash
python3 execution/organize_sheet.py \
  --sheet_url "URL" \
  --worksheet "SheetName" \
  --rules path/to/rules.json \
  [--dry_run]
```

**SPLIT SHEET SCRIPT (for creating multiple worksheet tabs within same spreadsheet):**
```bash
python3 execution/split_sheet.py \
  --url "SHEET_URL" \
  --num_splits 3
```

**WRONG SCRIPTS (do not use these):**
- ❌ `execution/organize_leads_sheet.py` (old, deprecated)
- ❌ `execution/organize_sheet_interactive.py` (UI only, builders incomplete)

**Supporting modules:**
- `execution/rule_engine/operators.py` - 22 operators for conditions
- `execution/rule_engine/evaluator.py` - Condition evaluation engine
- `execution/sheet_operations/delete_operation.py` - Delete rows logic
- `execution/sheet_operations/sort_operation.py` - Sort rows logic
- `execution/utils/backup_manager.py` - Automatic backup creation

## Outputs

1. **Modified Google Sheet** - Original sheet updated in-place
2. **Backup worksheet** - Timestamped backup tab (e.g., `Sheet1_backup_20251231_145032`)
3. **Execution summary** - Terminal output showing:
   - Initial row count
   - Operations executed
   - Final row count
   - Net change
   - Warnings (mass deletion, empty results, etc.)

## Workflow

### Step 1: Prepare Rules Template

Create JSON file in `templates/` directory (or use existing):

```json
{
  "version": "1.0",
  "metadata": {
    "name": "Template Name",
    "description": "What this does"
  },
  "sheet_config": {
    "create_backup": true,
    "backup_suffix": "_backup_{timestamp}"
  },
  "operations": [
    {
      "type": "delete",
      "order": 1,
      "description": "Human-readable description",
      "config": {
        "conditions": [
          {"column": "Email", "operator": "is_empty", "value": null}
        ],
        "logic": "AND"
      }
    },
    {
      "type": "sort",
      "order": 2,
      "description": "Sort description",
      "config": {
        "columns": [
          {"column": "Company Name", "ascending": true}
        ]
      }
    }
  ]
}
```

### Step 2: Validate Sheet Access

Ensure:
- Sheet URL is accessible
- OAuth credentials are valid
- User has edit permissions

### Step 3: Recommend Dry Run First

**Always suggest `--dry_run` first** to preview changes:

```bash
python3 execution/organize_sheet.py \
  --sheet_url "URL" \
  --rules templates/your_template.json \
  --dry_run
```

User can review:
- How many rows will be deleted
- What the final result will look like
- Any warnings (mass deletion, empty results)

### Step 4: Execute Operations

After user confirms dry run looks good:

```bash
python3 execution/organize_sheet.py \
  --sheet_url "URL" \
  --rules templates/your_template.json
```

System will:
1. Authenticate with Google Sheets
2. Load sheet into pandas DataFrame
3. Validate rules against sheet columns
4. Create backup worksheet
5. Execute operations in order
6. Write results back to sheet
7. Display summary

## Available Operators

### String Operators
- `equals` - Case-insensitive exact match
- `not_equals` - Not equal
- `contains` - Substring match
- `not_contains` - Doesn't contain substring
- `contains_any` - Contains ANY from list
- **`not_contains_any`** - Contains NONE from list (use for "keep only X" logic)
- `starts_with` - Starts with prefix
- `ends_with` - Ends with suffix
- `regex_match` - Regex pattern match

### Empty/Null Checks
- `is_empty` - Blank, null, NaN, or whitespace-only
- `is_not_empty` - Has content

### Numeric Operators
- `greater_than` - Numeric >
- `less_than` - Numeric <
- `greater_equal` - Numeric >=
- `less_equal` - Numeric <=
- `between` - Between two numbers (value: [min, max])

### Date Operators
- `older_than_days` - Date older than N days
- `newer_than_days` - Date within last N days
- `between_dates` - Between two dates (value: [start, end])
- `date_equals` - Date matches (ignoring time)

### List Operators
- `in_list` - Exactly matches any item in list
- `not_in_list` - Matches none of the items

## Natural Language Parser (Phase 3)

**Location:** `execution/nlp_parser.py`

The NLP parser converts natural language queries into operation configs **without external APIs**. Uses pattern matching, regex, and keyword detection.

### Supported Query Types

**Delete Operations:**
```
"remove rows where email is empty"
"delete rows where company is blank"
"get rid of invalid entries"
```

**Keep-Only Operations (Inverse Delete):**
```
"keep only founders and CEOs"
"only keep decision makers"
"filter to VPs and directors"
```

**Sort Operations:**
```
"sort by company name"
"order by job title descending"
"arrange by last contact newest first"
```

**Group Operations (Move to Tab):**
```
"move VPs to Hot Leads tab"
"send founders to High Priority"
"group CEOs into Decision Makers sheet"
```

**Filter Operations (Archive):**
```
"archive incomplete leads"
"archive rows where email is empty"
"move invalid entries to archive"
```

### How It Works

1. **Query Classification:** Detects operation type from keywords (delete, keep only, sort, move, archive)
2. **Column Matching:** Fuzzy matches column names ("email" → "Email Address")
3. **Operator Detection:** Maps natural language to operators ("is empty" → `is_empty`)
4. **Value Extraction:** Extracts values using regex patterns
5. **Decision-Maker Detection:** Auto-detects 20+ job title keywords (Founder, CEO, VP, etc.)

### Column Matching

**Exact match:**
- "email" matches "email" column

**Fuzzy match:**
- "email" matches "Email Address"
- "company" matches "Company Name"

**Aliases:**
- email → Email, Email Address, E-mail
- company → Company, Company Name, Organization
- job title → Job Title, Title, Position
- name → Name, Full Name, Contact Name

### Decision-Maker Keywords

Auto-detected in "keep only" and "move" operations:
- Founder, Co-Founder, CEO, Chief Executive
- Owner, President, Vice President, VP
- Director, Head of, CTO, CFO, COO, CMO
- C-Level, Executive

**Handles plural forms:** "VPs" → "VP", "founders" → "Founder"

### Interactive Mode

**Script:** `execution/organize_sheet_interactive.py`

**Features:**
1. Natural language input option
2. Shows parsed operation for confirmation
3. Automatic dry-run preview
4. Asks for confirmation before execution
5. Creates backup automatically

**Usage:**
```bash
python3 execution/organize_sheet_interactive.py
```

**Workflow:**
1. Enter Google Sheet URL
2. Select worksheet
3. Choose operation type (or use natural language)
4. Enter query in plain English
5. Review parsed operation
6. Preview changes (dry run)
7. Confirm and execute

## Operation Types

### Delete Operation

Remove rows matching conditions.

**Important Pattern: "Keep Only" Logic**

To KEEP rows matching criteria, use `not_contains_any` with DELETE:

```json
{
  "type": "delete",
  "description": "Keep only Founders/Owners",
  "config": {
    "conditions": [
      {
        "column": "Job Title",
        "operator": "not_contains_any",
        "value": ["Founder", "Owner", "CEO"]
      }
    ]
  }
}
```

This **deletes** rows where Job Title does NOT contain Founder/Owner/CEO.
Result: Only Founders/Owners/CEOs remain.

**Safety Features:**
- Warns if deleting >95% of rows
- Warns if all rows will be deleted
- Info message if no rows match condition

### Sort Operation

Sort by multiple columns with ascending/descending per column.

```json
{
  "type": "sort",
  "config": {
    "columns": [
      {"column": "Company Name", "ascending": true},
      {"column": "Last Contact", "ascending": false}
    ]
  }
}
```

NaN values automatically placed at end.

### Group Operation ✅

Move rows to different worksheet tabs based on conditions.

```json
{
  "type": "group",
  "order": 1,
  "description": "Move high-priority leads to Hot Leads tab",
  "config": {
    "conditions": [
      {"column": "job title", "operator": "contains_any", "value": ["Founder", "CEO"]}
    ],
    "logic": "AND",
    "target_worksheet": "Hot Leads",
    "create_if_missing": true,
    "remove_from_source": true
  }
}
```

**Features:**
- Creates target worksheet if it doesn't exist
- Validates column headers match before appending
- Can keep or remove rows from source worksheet
- Warns if target already has data (appends rows)

**Safety Features:**
- Column mismatch detection (prevents data corruption)
- Worksheet name validation (length, invalid characters)
- Info message if no rows match condition

**Status:** ✅ Production-ready (Phase 2)

### Filter Operation ✅

Archive rows to Archive worksheet (specialized group operation).

```json
{
  "type": "filter",
  "order": 1,
  "description": "Archive incomplete leads",
  "config": {
    "conditions": [
      {"column": "email", "operator": "is_empty", "value": null},
      {"column": "company", "operator": "is_empty", "value": null}
    ],
    "logic": "OR",
    "archive_worksheet": "Archive",
    "create_if_missing": true
  }
}
```

**Differences from Group:**
- Always removes from source (that's the point of archiving)
- Default target is "Archive" worksheet
- Archive-specific messaging

**Status:** ✅ Production-ready (Phase 2)

### Add Column Operation ✅

Add a temporary column with values based on conditions.

```json
{
  "type": "add_column",
  "order": 1,
  "description": "Add Priority column for sorting",
  "config": {
    "column_name": "Priority",
    "rules": [
      {
        "conditions": [
          {"column": "job title", "operator": "contains_any", "value": ["Founder", "CEO"]}
        ],
        "logic": "AND",
        "value": "1"
      }
    ],
    "default_value": "2"
  }
}
```

**Features:**
- First matching rule wins (priority order)
- Validates column name (length, invalid characters)
- Warns if column already exists (overwrites)
- Warns if no rules defined (all rows get default value)

**Use Case:** Add temporary priority column → sort by it → remove it

**Status:** ✅ Production-ready (Phase 1.5)

### Remove Column Operation ✅

Remove temporary columns after using them.

```json
{
  "type": "remove_column",
  "order": 3,
  "description": "Remove temporary Priority column",
  "config": {
    "columns": ["Priority"]
  }
}
```

**Features:**
- Can remove multiple columns at once
- Validates column names are strings
- Info message if column not found (doesn't error)

**Status:** ✅ Production-ready (Phase 1.5)

## Split Sheet Operation

Split a single Google Sheet worksheet into multiple new worksheets (tabs) within the same spreadsheet, evenly distributing rows. Useful for email campaigns, batch processing, or parallel workflows.

**Script:** `execution/split_sheet.py`

**When to use:**
- User wants to split a sheet for email campaign waves
- Need to divide leads/contacts into multiple batches
- Processing data in parallel across multiple tabs
- Creating test/production splits within same spreadsheet

**Features:**
- Handles sheets with duplicate column headers
- Creates new worksheets (tabs) within the same Google Spreadsheet
- Evenly distributes rows across splits
- Preserves all columns and data
- Auto-deletes existing split tabs if re-running (idempotent)
- Returns URLs for each new worksheet tab

**Usage:**
```bash
python3 execution/split_sheet.py \
  --url "SHEET_URL" \
  --num_splits 3
```

**Example output:**
```
Spreadsheet: Canada-Marketing-Agency-1-50-headcount
Source worksheet: Sheet1
Total data rows: 855
Rows per split: 285

Split 1/3 created:
  Worksheet: Split 1/3
  Rows: 285 (source rows 1 to 285)
  URL: https://docs.google.com/spreadsheets/d/.../edit#gid=2036174900

Split 2/3 created:
  Worksheet: Split 2/3
  Rows: 285 (source rows 286 to 570)
  URL: https://docs.google.com/spreadsheets/d/.../edit#gid=690189657

Split 3/3 created:
  Worksheet: Split 3/3
  Rows: 285 (source rows 571 to 855)
  URL: https://docs.google.com/spreadsheets/d/.../edit#gid=72687630

✓ Successfully created 3 new worksheets
Spreadsheet URL: https://docs.google.com/spreadsheets/d/1QzAPdm7rX5mzGorsYKU8gsNIGloazn9CKG0JBU_k8rQ
```

**Parameters:**
- `--url` (required): Source Google Sheets URL or ID
- `--num_splits` (optional): Number of worksheets to create (default: 3)

**How it works:**
1. Reads all values from source worksheet (including headers)
2. Calculates even distribution: `ceil(total_rows / num_splits)`
3. Creates new worksheets (tabs) within the same spreadsheet
4. Checks if worksheet name exists and deletes it first (idempotent operation)
5. Copies headers to each new worksheet
6. Distributes data rows evenly
7. Returns spreadsheet URL and individual worksheet URLs with gid anchors

**Safety notes:**
- Does not modify or delete the source worksheet
- Creates new tabs in the same spreadsheet
- If you re-run the script, it will delete existing "Split X/Y" tabs and recreate them
- Last split may have fewer rows if total doesn't divide evenly (e.g., 855 rows → 285, 285, 285)
- Handles duplicate headers by reading raw values (doesn't use `get_all_records()`)

**Cost:** Free (Google Sheets API only)

**Timing:** ~5-10 seconds for 3 splits, depends on sheet size and API response time

**Status:** ✅ Production-ready (Phase 2)

## Common Patterns

### Pattern 1: Clean Invalid Entries

```json
{
  "operations": [
    {
      "type": "delete",
      "order": 1,
      "description": "Remove rows with empty Email",
      "config": {
        "conditions": [
          {"column": "Email", "operator": "is_empty", "value": null}
        ]
      }
    },
    {
      "type": "delete",
      "order": 2,
      "description": "Remove rows with empty Company Name",
      "config": {
        "conditions": [
          {"column": "Company Name", "operator": "is_empty", "value": null}
        ]
      }
    }
  ]
}
```

### Pattern 2: Keep Only Decision-Makers

```json
{
  "type": "delete",
  "description": "Keep only Founders/CEOs/VPs/Directors",
  "config": {
    "conditions": [
      {
        "column": "Job Title",
        "operator": "not_contains_any",
        "value": ["Founder", "CEO", "VP", "Director", "Owner", "President"]
      }
    ]
  }
}
```

### Pattern 3: Multiple Conditions with AND

Delete rows where BOTH conditions are true:

```json
{
  "conditions": [
    {"column": "Email", "operator": "is_empty", "value": null},
    {"column": "Phone", "operator": "is_empty", "value": null}
  ],
  "logic": "AND"
}
```

Deletes rows with BOTH empty email AND empty phone.

### Pattern 4: Multiple Conditions with OR

Delete rows where EITHER condition is true:

```json
{
  "conditions": [
    {"column": "Email", "operator": "is_empty", "value": null},
    {"column": "Company Name", "operator": "is_empty", "value": null}
  ],
  "logic": "OR"
}
```

Deletes rows with EITHER empty email OR empty company.

## Edge Cases

### Column Name Mismatch

If column not found, system shows:
```
Column 'Job Title' not found in DataFrame.

Available columns:
  - Company Name
  - Email
  - Title

Did you mean: Title?
```

**Fix:** Check sheet for exact column names (case-sensitive).

### Mass Deletion Warning

If operation deletes >95% of rows:
```
WARNING: This operation will delete 98.5% of rows (1,230/1,247).
Only 17 rows will remain.
```

**Action:** Review conditions - may be too broad.

### Empty Result Set

If all rows deleted:
```
WARNING: This operation will delete ALL rows.
The sheet will be empty after this operation.
```

**Action:** Check conditions - likely too strict.

### No Rows Match

If no rows match deletion condition:
```
INFO: No rows match the deletion conditions. No changes will be made.
```

**Action:** Normal - conditions may be correct but no matching data exists.

### API Rate Limits

Backup creation includes automatic retry with exponential backoff.

### Permission Errors

If sheet is read-only:
```
Cannot create backup: Sheet appears to be read-only.
Ensure you have edit permissions.
```

**Action:** Request edit access from sheet owner.

## Example Templates

### `templates/clean_leads.json`
- Delete rows with empty Email
- Keep only Founders/Owners/CEOs
- Sort by Company Name

### `templates/organize_leads_full.json`
- Delete rows with empty Email
- Delete rows with empty Company Name
- Keep only decision-makers
- Sort by Company Name, then Job Title

### `templates/simple_sort.json`
- Just sort by Company Name (useful for testing)

## Testing

Run integration tests before using on real data:

```bash
python3 execution/test_operators.py
python3 execution/test_evaluator.py
python3 execution/test_integration.py
```

All should output: `✓ All tests passed!`

## Costs & Timing

- **Cost:** Free (Google Sheets API has generous free tier)
- **Timing:** ~2-5 seconds for sheets with <1000 rows
- **API Quotas:** 500 requests/100 seconds per user (backup creation uses 1 request)

## Current Status (As of 2025-12-31)

### ✅ Phase 1 Complete
- ✅ Delete operation (with mass deletion warnings)
- ✅ Sort operation (single/multiple columns)
- ✅ 22 operators (string, numeric, date, null checks)
- ✅ Dry-run mode
- ✅ Automatic backups

### ✅ Phase 1.5 Complete (Column Operations)
- ✅ Add column operation (conditional values)
- ✅ Remove column operation (cleanup)
- ✅ Use case: Sort by priority without permanent columns

### ✅ Phase 2 Complete (Multi-Worksheet Operations)
- ✅ Group operation (move rows to different tabs)
- ✅ Filter operation (archive invalid entries)
- ✅ Column header validation (prevents data corruption)
- ✅ Worksheet name validation
- ✅ Optimized API calls (no redundancy)
- ✅ Split sheet operation (create multiple worksheet tabs within same spreadsheet with even distribution)

### ✅ Phase 3 Complete (Interactive Mode with Natural Language)
- ✅ Interactive CLI UI (menu, prompts, previews)
- ✅ Local NLP parser (no external APIs required)
- ✅ All operation builders implemented with NLP support
- ✅ Natural language query parsing (pattern-based, regex + keywords)
- ✅ Automatic dry-run previews before execution
- ✅ Integration with existing organize_sheet.py engine

## Limitations (Current)

- ⚠️ NLP parser uses pattern matching (not AI-based, limited to defined patterns)
- ⚠️ Cannot modify individual cell values (only row-level operations)
- ⚠️ No scheduled/automated execution (webhook support exists separately)
- ⚠️ Multi-column conditions in NLP require "where" syntax

## Future Phases

**Phase 4 (Planned):**
- Performance optimization for large datasets (>10k rows)
- Batch processing support
- Advanced NLP patterns (complex multi-condition queries)
- Template saving from interactive sessions
- Comprehensive type hints and better error messages

**Phase 5 (Planned):**
- Telegram bot integration for remote sheet management
- Scheduled operations via webhooks
- Multi-sheet operations (cross-sheet references)
- Cell-level modifications (not just row operations)

## Known Issues (From Code Review)

### High Priority
- **Logging:** All scripts use `print()` instead of Python logging module (affects debugging)
- **Error Handling:** `get_credentials()` needs better error messages for auth failures
- **API Safety:** `write_to_sheet()` needs error handling for rate limits and permission errors
- **Validation:** Should check that first row of sheet contains headers before processing

### Medium Priority
- **Code Duplication:** Column validation logic duplicated between evaluator.py and sort_operation.py
- **Hardcoded Thresholds:** Mass deletion threshold (95%) not configurable
- **Type Hints:** No type hints in codebase (harder to maintain)

### Addressed in Phase 1
✅ Edge case handling for None/NaN/empty strings
✅ Backup creation before modifications
✅ Mass deletion warnings
✅ Dry-run mode
✅ Comprehensive operator set (22 operators)

## Changelog

See `Changelog/2025-12-31.md` for implementation history and code review findings.
