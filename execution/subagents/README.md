# Sub-Agent System

This directory contains the sub-agent architecture that supports the orchestration layer with specialized analysis using **Claude Code's built-in Task tool**.

## Purpose

Sub-agents are **Task agents** spawned by the orchestrator to provide:
1. **Reviewer**: Zero context inheritance for objective code quality analysis
2. **Documenter**: Context-aware directive synchronization after self-annealing
3. **Token efficiency**: Uses Claude Code's existing token budget (no external API needed)

## Architecture: Task Agent Pattern

Sub-agents use **Claude Code's native Task tool**, not external Python scripts:

```
Orchestrator (main agent)
    ↓
Reads prompt template from prompts/
    ↓
Injects variables (script_path, learnings, etc.)
    ↓
Spawns Task agent (subagent_type='general-purpose')
    ↓
Task agent executes with specific context rules
    ↓
Returns results to orchestrator
```

**Key Innovation:** The reviewer has ZERO context inheritance (objective), while the documenter HAS context (knows what was learned).

## Directory Structure

```
execution/subagents/
├── prompts/
│   ├── reviewer_prompt.md      # Instructions for reviewer Task agent
│   └── documenter_prompt.md    # Instructions for documenter Task agent
├── README.md                   # This file
├── reviewer.py.deprecated      # Old Python script (no longer used)
└── documenter.py.deprecated    # Old Python script (no longer used)
```

---

## Sub-Agent: Reviewer

**Prompt Template:** `prompts/reviewer_prompt.md`
**Purpose:** Code quality assurance with zero context contamination
**Context Inheritance:** NONE (completely fresh eyes)

### When Orchestrator Invokes (Automatic)

- After creating a new script in `execution/`
- After modifying an existing script (>10 lines changed)
- Before deploying webhooks or production tools
- After fixing a bug (post-fix verification)

### How It Works

1. Orchestrator reads `execution/subagents/prompts/reviewer_prompt.md`
2. Injects `{script_path}` variable
3. Spawns Task agent with `subagent_type='general-purpose'`
4. **Task agent has ZERO access to orchestrator's conversation**
5. Task agent must use Read tool to examine script from disk
6. Returns structured review (Critical/High/Medium/Low issues)
7. Orchestrator applies Critical/High priority fixes

### What Reviewer Analyzes

1. **Efficiency** - Performance bottlenecks, unnecessary operations, optimizations
2. **Effectiveness** - Correctness, edge cases, input validation
3. **Security** - API key handling, injection vulnerabilities, data leaks
4. **Code Quality** - Readability, maintainability, error handling
5. **Best Practices** - Pythonic patterns, modern standards
6. **Architecture** - Separation of concerns, modularity

### Output Format

```
## Executive Summary
[2-3 sentences]

## Critical Issues (Must Fix)
- Issue: [Description]
  Location: [Line numbers]
  Impact: [What could go wrong]
  Fix: [Specific recommendation]

## High Priority (Should Fix)
...

## Medium Priority (Recommended)
...

## Low Priority (Nice to Have)
...

## Positive Aspects
[What the code does well]
```

### Reviewer Never Sees

- Orchestrator's conversation history
- What the user said
- What errors occurred previously
- Any accumulated context

**Only sees:** The prompt and the script file (via Read tool)

---

## Sub-Agent: Documenter

**Prompt Template:** `prompts/documenter_prompt.md`
**Purpose:** Keeps directives synchronized with actual script behavior
**Context Inheritance:** YES (needs to know what was learned)

### When Orchestrator Invokes (Automatic)

- After completing a self-annealing cycle
- After discovering API changes (timing, costs, rate limits)
- After adding new features or parameters to scripts
- After encountering and handling edge cases

### How It Works

1. Orchestrator reads `execution/subagents/prompts/documenter_prompt.md`
2. Injects `{directive_name}` and `{learnings_section}` with full context
3. Spawns Task agent with `subagent_type='general-purpose'`
4. **Task agent HAS ACCESS to orchestrator's context** (what changed, why)
5. Task agent uses Read to examine directive and scripts
6. Task agent uses Edit to update directive
7. Task agent uses Write to append to `Changelog/YYYY-MM-DD.md`
8. Returns summary of changes to orchestrator

### What Documenter Does

1. Reads directive at `directives/{directive_name}.md`
2. Extracts script references from directive
3. Reads each referenced script to understand actual behavior
4. Checks `Changelog/` for past learnings
5. Compares directive vs reality to find discrepancies:
   - Missing/incorrect parameters
   - Outdated cost/timing estimates
   - Undocumented edge cases
   - Changed error handling
6. Uses Edit tool to update directive
7. Uses Write tool to append to daily changelog

### Access & Permissions

**READ access:**
- All files (`execution/`, `directives/`, `Changelog/`)

**WRITE access:**
- `directives/*.md` - Can edit directive files
- `Changelog/YYYY-MM-DD.md` - Can append to daily changelog

**CANNOT modify:**
- `execution/` scripts
- `.env` files
- System files (CLAUDE.md, etc.)

### Documenter Does See

- What the orchestrator learned during self-annealing
- What changes were made to scripts
- Why the changes were needed
- Context from the entire debugging/fixing process

**This context is ESSENTIAL** for the documenter to accurately update directives with learnings.

---

## Comparison: Reviewer vs Documenter

| Aspect | Reviewer | Documenter |
|--------|----------|------------|
| **Context Inheritance** | NONE (zero context) | YES (full context) |
| **When Invoked** | After writing/modifying code | After self-annealing completes |
| **Purpose** | Objective code quality check | Document learnings |
| **Sees Conversation** | ❌ No | ✅ Yes |
| **Write Access** | ❌ Read-only | ✅ Can edit directives & changelog |
| **Why Different** | Needs objectivity | Needs context to document learnings |

---

## Integration with Self-Annealing Loop

```
Error occurs in script
    ↓
Orchestrator fixes the script
    ↓
[REVIEWER] → Verify fix is complete and robust (zero context)
    ↓
Orchestrator applies Critical/High priority recommendations
    ↓
Test the fix
    ↓
[DOCUMENTER] → Capture learnings in directive (with context)
    ↓
System is now stronger
```

---

## Token Efficiency

**Both sub-agents use Claude Code's token budget:**
- No external API keys needed (removed ANTHROPIC_API_KEY requirement)
- No separate billing
- Counts toward your Claude Code usage
- More cost-effective than external API calls

**Trade-off accepted:**
- Uses your token budget instead of external API
- But eliminates need for API key management
- Simpler architecture, fewer dependencies
- Still maintains zero context inheritance for reviewer (via Task tool design)

---

## Quick Reference

| Need | Sub-Agent | Context? | Tool Used |
|------|-----------|----------|-----------|
| Review code quality | Reviewer | ❌ No | Task (zero context) |
| Update directive | Documenter | ✅ Yes | Task (with context) |
| Objective analysis | Reviewer | ❌ No | Fresh eyes required |
| Capture learnings | Documenter | ✅ Yes | Needs to know what happened |

---

## Migration Notes

**Old approach (deprecated):**
- Standalone Python scripts (`reviewer.py`, `documenter.py`)
- Required ANTHROPIC_API_KEY in `.env`
- External API calls to Claude Opus 4.5
- Command-line invocation: `python3 execution/subagents/reviewer.py <script>`

**New approach (current):**
- Prompt templates in `prompts/` directory
- Uses Claude Code's Task tool
- No external API key needed
- Spawned automatically by orchestrator using Task tool

**Files deprecated:**
- `reviewer.py.deprecated` - Old Python script
- `documenter.py.deprecated` - Old Python script

These files are kept for reference but are no longer used.
