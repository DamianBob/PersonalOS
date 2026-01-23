# Testing Instructions for Organize Sheet Fix

## Problem That Was Fixed

**Issue Reported:** A new Claude instance ran organize operations WITHOUT asking the user what they wanted to filter, delete, or modify.

**Root Cause:** The directive didn't clearly specify that interactive workflow was REQUIRED.

**Fix Applied:** Updated [directives/organize_sheet.md](directives/organize_sheet.md) with prominent "⚠️ CRITICAL: ALWAYS ASK USER FIRST" section and 5-step workflow.

---

## What Changed

### 1. Directive Updated ([directives/organize_sheet.md](directives/organize_sheet.md))

Added at the very top (right after frontmatter):

```markdown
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
```

### 2. Helper Script Created ([execution/ask_user_and_build_rules.py](execution/ask_user_and_build_rules.py))

Makes it easy for agents to preview sheet data:

```bash
python3 execution/ask_user_and_build_rules.py "SHEET_URL" [--worksheet "Tab"]
```

**Output:**
- Lists all worksheets
- Shows total rows/columns
- Displays column names (numbered)
- Previews first 5 rows

### 3. Workflow Steps Added to Directive

The directive now has a clear 5-step workflow that agents MUST follow:

- **Step 1:** Understand What User Wants (ask questions)
- **Step 2:** Show Data Preview (run helper script)
- **Step 3:** Build Rules Interactively (ask column, condition, value)
- **Step 4:** Preview Changes (--dry_run first, ALWAYS)
- **Step 5:** Get Confirmation (ask before applying)

### 4. Script Clarification

Added clear guidance on which scripts to use:
- ✅ **CORRECT:** `execution/organize_sheet.py`
- ❌ **WRONG:** `execution/organize_leads_sheet.py` (deprecated)
- ❌ **WRONG:** `execution/organize_sheet_interactive.py` (incomplete)

---

## How to Test

### Automated Verification (Already Done ✅)

Run the verification script to check structure:

```bash
python3 execution/test_workflow.py
```

**Expected Result:**
```
🎉 ALL TESTS PASSED!

The workflow is properly configured.
A new Claude instance should now:
  1. Read the directive with CRITICAL section
  2. Ask user what they want to do
  3. Show data preview using helper script
  4. Build rules interactively
  5. Preview with --dry_run
  6. Get confirmation before applying
```

### Real-World Testing (Needs Your Action)

To fully validate the fix works in practice:

1. **Open a NEW Claude Code instance** (fresh context)

2. **Provide a Google Sheet URL**, for example:
   ```
   I want to organize this Google Sheet:
   https://docs.google.com/spreadsheets/d/YOUR_SHEET_ID/edit
   ```

3. **Watch what the agent does**

   **Expected behavior (CORRECT):**
   - ✅ Agent reads [directives/organize_sheet.md](directives/organize_sheet.md)
   - ✅ Agent asks "What do you want to do with this sheet?"
   - ✅ Agent runs helper script to show preview
   - ✅ Agent asks which columns to filter on
   - ✅ Agent asks what conditions to use
   - ✅ Agent runs `--dry_run` to preview changes
   - ✅ Agent asks "Do you want to proceed?" before applying

   **Wrong behavior (if bug still exists):**
   - ❌ Agent immediately runs operations without asking
   - ❌ Agent uses pre-made templates without confirmation
   - ❌ Agent modifies data without showing preview
   - ❌ Agent doesn't ask what you want to do

4. **If it works correctly:**
   - The fix is validated
   - You can safely use the system

5. **If it still runs without asking:**
   - Report to developer immediately
   - Do NOT proceed with operations
   - Check which script the agent tried to use

---

## Test Cases

### Test Case 1: Simple Sort Request

**User says:** "Organize this sheet: [URL]"

**Expected agent response:**
1. "Let me preview your sheet first"
2. [Runs helper script to show data]
3. "What would you like to do with this sheet?"
   - Options: Delete rows, Sort rows, Filter/archive, Group/move, etc.
4. [User chooses sort]
5. "Which column should I sort by?"
6. [Interactive prompts for column, order]
7. "Here's what will happen: [shows --dry_run results]"
8. "Do you want to proceed?"

### Test Case 2: Delete Request

**User says:** "Clean up this sheet by removing invalid entries: [URL]"

**Expected agent response:**
1. "Let me preview your sheet first"
2. [Shows data preview]
3. "What makes an entry 'invalid' in your case?"
   - "Which column should I check?"
   - "What condition? (empty, contains, equals, etc.)"
4. [Builds rules interactively]
5. "Here's a preview: [X] rows will be deleted"
6. "⚠️ WARNING: This will permanently delete rows. Do you want to proceed?"

### Test Case 3: Vague Request (should ask for clarification)

**User says:** "Fix my sheet: [URL]"

**Expected agent response:**
1. "Let me preview your sheet first"
2. [Shows data]
3. "What would you like me to fix? I can help with:"
   - Deleting rows based on conditions
   - Sorting by columns
   - Moving rows to different tabs
   - Archiving incomplete entries
   - Organizing by priority
4. "Which operation would you like?"

---

## Success Criteria

The fix is successful if:

- ✅ Agent ALWAYS asks before running operations
- ✅ Agent ALWAYS shows data preview first
- ✅ Agent ALWAYS uses `--dry_run` before applying changes
- ✅ Agent ALWAYS gets confirmation from user
- ✅ Agent NEVER uses deprecated scripts
- ✅ Agent NEVER assumes what user wants

---

## Files Modified

- [directives/organize_sheet.md](directives/organize_sheet.md) - Added CRITICAL section and workflow
- [execution/ask_user_and_build_rules.py](execution/ask_user_and_build_rules.py) - New helper script
- [Changelog/2025-12-31.md](Changelog/2025-12-31.md) - Documented fix at 19:00 and verification at 19:30
- [execution/test_workflow.py](execution/test_workflow.py) - Automated verification script

---

## Changelog Reference

For detailed history, see:
- [Changelog/2025-12-31.md](Changelog/2025-12-31.md) - Section "19:00 - CRITICAL FIX: Directive Updated for Interactive Mode"
- [Changelog/2025-12-31.md](Changelog/2025-12-31.md) - Section "19:30 - Workflow Verification: Tests Confirm Fix is Complete"

---

## Questions?

If the agent still runs operations without asking:

1. Check which script it tried to use (should be `organize_sheet.py`)
2. Check if it read the directive (look for "organize_sheet.md" in logs)
3. Verify the directive has the CRITICAL section at the top
4. Run `python3 execution/test_workflow.py` to verify structure
5. Report the issue with full details of what the agent did

**Expected fix timeline:** Immediate (directive already updated)

**Status:** ✅ Fix applied, awaiting real-world validation
