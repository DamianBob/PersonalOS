---
description: Automatically append changelog entries to directives when they are modified
triggers: ["track directive changes", "directive changelog", "inline changelog", "update directive history"]
inputs: Directive name, what changed, why it changed, who/what made the change
outputs: Updated directive with inline changelog entry at the bottom
---

# Track Directive Changes

## Goal
Automatically append an inline changelog entry to the bottom of a directive whenever it's modified. This creates a persistent audit trail within each directive file, complementing the daily changelogs in `Changelog/`.

## Why This Matters

**Problem:** Currently, directive change history lives only in `Changelog/YYYY-MM-DD.md` files. To understand a directive's evolution, you must:
1. Read the directive
2. Search through multiple dated changelog files
3. Piece together the history manually

**Solution:** Append a changelog section to the bottom of each directive file. This provides:
- **Immediate context**: See what changed and why without leaving the file
- **Evolution tracking**: Understand how the directive evolved over time
- **Self-annealing memory**: Know what's been tried before to avoid repeating mistakes
- **Audit trail**: Track user edits vs automated updates vs self-annealing fixes

## When to Use

**Automatic triggers (no user confirmation needed):**
- ✅ After documenter updates a directive (self-annealing)
- ✅ After reviewer suggests changes that get applied
- ✅ When orchestrator directly edits a directive based on learnings
- ✅ When user explicitly modifies a directive

**Should NOT trigger for:**
- ❌ Initial directive creation (no history yet)
- ❌ Typo fixes (unless they change meaning)
- ❌ Formatting-only changes (whitespace, markdown)
- ❌ Reading a directive without changes

## Process

### 1. Detect Directive Modification

The orchestrator monitors when directives are modified through:
- **Documenter agent** completing updates
- **User editing** a directive file
- **Orchestrator directly applying** changes
- **Reviewer recommendations** being implemented

### 2. Generate Changelog Entry

Create a changelog entry with:
- **Date/Time**: When the change occurred
- **Change type**: [User Edit | Self-Annealing | Documenter | Reviewer Fix | API Change]
- **What changed**: Specific sections or parameters modified
- **Why**: Reason for the change (bug fix, API update, edge case, performance)
- **Impact**: How this affects directive usage (optional)

### 3. Append to Directive

Add a **low-verbosity** entry to a `## Changelog` section at the bottom of the directive file:

```markdown
## Changelog

- **2026-01-03 14:30** | Self-Annealing: API timing 15min→5min, cost $2→$0.80/1k rows
- **2025-12-31 09:15** | User Edit: Added `--format json` parameter
- **2025-12-28 16:20** | API Change: Rate limit 100/min→500/min
```

### 4. Format Rules

**Changelog section placement:**
- Always at the **bottom** of the directive
- After all other sections (Learnings, Edge Cases, etc.)
- Use `## Changelog` as section header
- Each entry is a single bullet point

**Entry format (low verbosity):**
```markdown
- **YYYY-MM-DD HH:MM** | [Category]: [Brief description of change]
```

**Verbosity principle:**
- **Inline changelog**: 1 line per change, concise summary only
- **Daily changelog**: Full details with context, reasoning, and impact
- The inline version is a quick reference; the daily changelog has the full story

**Categories:**
- `Self-Annealing` - Automated fix from error handling
- `Documenter` - Documenter agent update
- `Reviewer Fix` - Applied reviewer recommendations
- `API Change` - External API behavior changed
- `User Edit` - Direct user modification
- `Performance` - Optimization or timing changes
- `Edge Case` - Handling new edge case discovered
- `Feature Addition` - New capability added to script

### 5. Deduplication

**Prevent duplicate entries:**
- Check if an entry with the same timestamp already exists
- If the directive was updated multiple times in the same minute, append details to existing entry
- Don't create separate entries for each minor tweak during the same session

**Consolidation rule:**
If multiple small changes happen within 5 minutes by the same source (e.g., documenter), consolidate them into one entry:

```markdown
- **2026-01-03 14:30** | Documenter: API timing 15min→5min, cost $2→$0.80/1k, added bulk endpoint docs
```

## Integration with Existing Changelog System

This directive **complements** the existing `Changelog/YYYY-MM-DD.md` system:

**Daily changelog (`Changelog/YYYY-MM-DD.md`):**
- Central log of ALL directive changes across the system
- One file per day
- Used for daily review and system-wide tracking
- Format: `## HH:MM - Updated: directive_name.md`

**Inline changelog (within directive file):**
- Local log of changes to THIS specific directive
- Always at bottom of directive file
- Used when reading the directive to understand its evolution
- Format: `### YYYY-MM-DD HH:MM | Category`

**Both are written together:**
When a directive is updated:
1. Documenter/orchestrator edits the directive content
2. Documenter/orchestrator appends inline changelog entry
3. Documenter/orchestrator appends to daily `Changelog/YYYY-MM-DD.md`

## Tool Integration

### Documenter Agent Updates

When the **documenter agent** completes, it should:

1. **Edit directive content** (existing behavior)
2. **NEW: Append inline changelog entry** to `## Changelog` section
3. **Append to daily changelog** (existing behavior)

**Modified documenter workflow:**
```
Documenter finishes updates
     ↓
Edit: Apply content changes to directive
     ↓
Edit: Append inline changelog entry to directive
     ↓
Write: Append to Changelog/YYYY-MM-DD.md
     ↓
Return summary to orchestrator
```

### Orchestrator Direct Updates

When the **orchestrator** directly edits a directive:

1. Make the content change
2. Immediately append inline changelog entry
3. Append to daily changelog
4. Continue workflow

### User Manual Edits

When the **user** manually edits a directive:

The orchestrator should:
1. Detect the change (via file modification time or user mention)
2. Ask user: "What changed and why?" (brief description)
3. Append inline changelog entry on user's behalf
4. Append to daily changelog

**Simplified flow for user edits:**
- If user says "I updated X directive", prompt: "What did you change?"
- Append changelog with their description
- Don't require formal format from user, just capture intent

## Example: Full Directive with Inline Changelog

```markdown
---
description: Scrape leads from target websites using Apify
triggers: ["scrape leads", "get leads", "find prospects"]
inputs: List of target URLs or domains
outputs: CSV file with lead data in .tmp/
---

# Scrape Leads

## Goal
[directive content here...]

## Process
[execution steps here...]

## Edge Cases
[edge cases here...]

## Learnings
[learnings here...]

## Changelog

- **2026-01-03 14:30** | Self-Annealing: API timing 15min→5min, cost $2→$0.80/1k rows
- **2025-12-31 09:15** | User Edit: Added `--format json` parameter
- **2025-12-28 16:20** | API Change: Rate limit 100/min→500/min
```

**Note:** Full details (reasoning, impact, context) are stored in the corresponding daily changelog files (`Changelog/YYYY-MM-DD.md`). The inline version is just a quick reference.

## Success Criteria

✅ Every directive modification triggers inline changelog entry
✅ Changelog entries are concise but informative
✅ Categories accurately reflect change source
✅ Timestamps are accurate (YYYY-MM-DD HH:MM format)
✅ Both inline and daily changelogs are updated together
✅ No duplicate entries for the same change
✅ Changelog section always at bottom of directive
✅ Easy to scan the history at a glance

## Edge Cases

### Directive Has No Changelog Section Yet
- Create it automatically when first change is made
- Add `## Changelog` header before first entry
- Place at absolute bottom of file

### Multiple Changes in Same Minute
- Consolidate into single entry with bullet points under `**Changed:**`
- Use the first change's timestamp

### Very Long Changelog (>20 entries)
- Keep all entries (don't auto-prune)
- Historical context is valuable
- If file becomes unwieldy, user can manually archive old entries

### Conflict Between Inline and Daily Changelog
- Both should match, but if they diverge:
- **Trust the inline changelog** (it's closer to the source)
- Daily changelog may have been manually edited

### User Reverts a Change
- Add new changelog entry documenting the reversion
- Format: `**Changed:** Reverted [previous change] **Reason:** [why it was reverted]`

### Formatting-Only Changes
- Don't log these unless they affect readability/usability
- Examples to skip: whitespace cleanup, markdown formatting
- Examples to log: restructured sections, reordered content

## Implementation Notes

**For the orchestrator:**
1. After any directive edit, immediately call this tracking logic
2. Use Edit tool to append to `## Changelog` section
3. If section doesn't exist, create it first
4. Always append to daily changelog too (dual logging)

**For the documenter agent:**
1. Update `execution/subagents/prompts/documenter_prompt.md` to include inline changelog instructions
2. Documenter should append both inline and daily changelogs automatically
3. Include changelog preview in documenter's summary output

**Changelog generation template:**
```markdown
- **{YYYY-MM-DD} {HH:MM}** | {Category}: {brief_summary_of_change}
```

**Keep it to one line.** Use abbreviations and symbols:
- `→` for changes (e.g., `15min→5min`)
- `/` for units (e.g., `$0.80/1k rows`)
- Common abbreviations: `param`, `API`, `docs`, `config`

## Outputs

**Primary output:**
- Updated directive file with new inline changelog entry at bottom

**Secondary output:**
- Updated daily changelog at `Changelog/YYYY-MM-DD.md` (existing behavior)

**Return to orchestrator/user:**
- Confirmation message: "Logged change to [directive_name].md changelog"
- Don't show full changelog entry unless asked

## Migration Plan

**For existing directives without inline changelogs:**
- Don't retroactively populate old changes
- Start fresh from next modification
- If historical context is critical, user can manually add summary entry

**First entry format for migrated directives:**
```markdown
- **2026-01-03 14:00** | System: Initialized inline changelog tracking
```

## Changelog

- **2026-01-03 14:45** | User Request: Created directive for low-verbosity inline changelog tracking
