---
description: Review scripts and update directives to reflect current behavior
triggers: ["update directives", "review documentation", "sync directives", "document changes", "documenter"]
inputs: Directive name(s) and optional context about changes/learnings
outputs: Updated directive files with daily changelog entries
---

# Directive Documenter

## Goal
Analyze execution scripts and update their corresponding directives to reflect current behavior, learnings, and edge cases discovered through self-annealing. Maintains alignment between Layer 1 (directives) and Layer 3 (execution scripts).

## When to Use

Run the documenter after:
- Fixing bugs or errors in execution scripts
- Discovering API constraints, rate limits, or timing changes
- Adding new features or parameters to scripts
- Encountering and handling edge cases
- Completing self-annealing cycles

## Tool
**Method:** Claude Code Skill (forked context sub-agent)
**Skill Location:** `.claude/skills/documenter-subagent/SKILL.md`
**Model:** Claude Opus 4.5 (configured in skill YAML)
**Token Source:** Uses Claude Code's token budget (no external API key needed)
**Context Inheritance:** YES - documenter has access to orchestrator's context (what was learned, what changed)
**Access:**
- READ: All files (`execution/`, `directives/`, `Changelog/`)
- WRITE: Only `directives/*.md` and `Changelog/*.md`
- CANNOT modify: `execution/` scripts, `.env`, system files

## Process

### 1. Automatic Invocation by Orchestrator

The orchestrator **automatically** spawns a documenter Task agent after:
- Completing a self-annealing cycle (fixing a bug in execution script)
- Discovering API changes (timing, costs, rate limits)
- Adding new features or parameters to scripts
- Encountering and handling edge cases

**How it works:**
```
Orchestrator finishes self-annealing
     ↓
Invokes: Skill(skill="documenter-subagent", args="directive_name=...")
     ↓
Claude Code spawns forked context sub-agent WITH learnings context
     ↓
Sub-agent reads: directives/update_directives.md (this file)
     ↓
Sub-agent has ACCESS to orchestrator's learnings
     ↓
Sub-agent Reads target directive and scripts
     ↓
Sub-agent Edits directive with updates (Edit tool)
     ↓
Sub-agent Writes to Changelog/YYYY-MM-DD.md (Write tool)
     ↓
Returns summary of changes to orchestrator
```

**The documenter DOES see:**
- What the orchestrator learned
- What changes were made to scripts
- Why the changes were needed
- Context from the self-annealing process

**The documenter uses Edit/Write tools to:**
- Update directive files in `directives/`
- Append to daily changelog in `Changelog/YYYY-MM-DD.md`

### 2. What the Documenter Does

The script will:

1. **Read the directive** and extract referenced execution scripts
2. **Analyze each script** to understand actual behavior:
   - Parameters and command-line arguments
   - API calls and dependencies
   - Error handling patterns
   - Output formats and file locations
   - Environment variables required
   - Performance characteristics
3. **Check changelog history** in `Changelog/` for past learnings
4. **Compare directive vs reality** to find discrepancies:
   - Missing/incorrect parameters
   - Outdated cost/timing estimates
   - Undocumented edge cases
   - Changed error handling
5. **Automatically apply updates** to the directive (unless `--no-apply` is used)
6. **Log to daily changelog** in `Changelog/YYYY-MM-DD.md`

### 3. Task Agent Output Format

The documenter Task agent should structure its response to the orchestrator:

**Minimal summary (for normal operation):**
```
Updated scrape_leads.md:
- Corrected API timing: 15min → 5min (bulk endpoint)
- Added batch processing documentation
- Updated cost estimate: $2 → $0.80 per 1000 rows

Changelog: Changelog/2025-12-28.md
```
- Concise, actionable
- Easy for orchestrator to report to user
- **Use this for normal operation**

**Detailed analysis (for debugging):**
If the orchestrator needs detailed information for debugging, the Task agent can provide:
- Full list of discrepancies found
- Specific line-by-line changes made
- Confidence assessment
- Any ambiguities that need manual review

**What gets saved:**
- Directive edits: Applied directly to `directives/[name].md` via Edit tool
- Changelog entry: Appended to `Changelog/YYYY-MM-DD.md` via Write tool
- Both saved automatically by Task agent before returning summary

### 4. Changelog Format

All updates on a given day append to `Changelog/YYYY-MM-DD.md`:

```markdown
# Changelog 2025-12-28

## 14:32 - Updated: scrape_leads.md
- Corrected API timing estimate: 15min → 5min (bulk endpoint)
- Added documentation for batch processing
- Updated cost estimate: $2 → $0.80 per 1000 rows

## 16:45 - Updated: create_proposal.md
- Added error handling for missing template IDs
- Clarified PandaDoc API requirements
```

## Access Controls

**READ access:**
- All files (for analysis)
- `execution/` scripts
- `directives/` files
- `Changelog/` entries

**WRITE access (RESTRICTED):**
- `directives/*.md` - Can update directives
- `Changelog/*.md` - Can create changelog entries
- **CANNOT modify:**
  - `execution/` scripts (read-only)
  - `.env` files
  - System instruction files (CLAUDE.md, etc.)
  - Configuration files

## Safety Principles

1. **Never delete directives** without explicit confirmation
2. **Update, don't rewrite** - Preserve structure and tone
3. **Always create changelog entries** when updating
4. **Trust the code** - If script and directive conflict, code is truth
5. **Flag ambiguity** - Report uncertain changes to orchestrator

## Edge Cases

**No Changelog Entries**
- Rely on script analysis alone
- Still create changelog for the review

**Script Not Found**
- Report error - may indicate deleted script or stale directive

**Multiple Scripts Per Directive**
- Review all scripts mentioned
- Update directive to show relationships (e.g., parallel vs sequential)

**Conflicting Information**
- Trust the script over changelog or old directive
- Flag significant conflicts for manual review

**Cost/Timing Changes >20%**
- Highlight prominently - may affect user budgets

## Model Selection

The documenter uses **Claude Opus 4.5** for:
- Deep code comprehension
- Cross-domain reasoning (code → natural language instructions)
- Nuanced understanding of what details matter
- Clear, actionable writing

## Orchestrator Usage Pattern

**When you (orchestrator) invoke the documenter:**

1. **Invoke the skill:**
   - Use Skill tool: `Skill(skill="documenter-subagent", args="directive_name=scrape_leads")`
   - Pass context about what was learned in your conversation

2. **Claude Code handles the rest:**
   - Spawns forked context sub-agent WITH your learnings context
   - Sub-agent reads this directive for instructions
   - Sub-agent has FULL context about what was learned

3. **Sub-agent executes:**
   - Reads target directive and execution scripts
   - Uses Edit tool to update directive
   - Uses Write tool to append to `Changelog/YYYY-MM-DD.md`
   - Returns summary to you

4. **Report to user** (if they asked):
   ```
   "Updated scrape_leads.md - bulk API timing corrected to 5min. Logged to Changelog/2026-01-13.md"
   ```

**When to run:**
- After completing self-annealing cycle
- After discovering API changes
- After adding new features to scripts
- User explicitly requests directive updates

**When NOT to run:**
- During active debugging
- For trivial one-line changes
- When no scripts were modified

## Example Workflow

**Scenario:** You discover scrape timing is now 5 min instead of 15 min

1. Fix script to use bulk API
2. Test and confirm it works
3. Spawn documenter Task agent with context:
   - Learnings: "Switched to bulk API, timing reduced from 15min to 5min for 1000 rows"
   - Directive: "scrape_leads"
4. Task agent:
   - Edits `directives/scrape_leads.md`
   - Writes to `Changelog/2025-12-28.md`
   - Returns summary
5. Report to user: "Directive updated to reflect 5min timing. Logged to Changelog/2025-12-28.md"

## Outputs

1. **Updated directive** - `directives/[name].md` with corrected information
2. **Daily changelog** - `Changelog/YYYY-MM-DD.md` with timestamped entry
3. **JSON summary** - Machine-readable result (when using `--format json`)

## Success Criteria

✅ Directive matches actual script behavior
✅ All parameters documented correctly
✅ Edge cases have clear solutions
✅ Cost/timing accurate within 20%
✅ Daily changelog records all changes
✅ No writes outside `directives/` and `Changelog/`
✅ Token-efficient output for orchestrator

## Learnings

*This section will populate as the documenter runs and discovers patterns across the codebase.*
