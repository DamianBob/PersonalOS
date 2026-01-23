# DEPRECATED: Old Sub-Agent Implementation

**Date:** 2026-01-13

## What Changed

The sub-agent architecture has been migrated from standalone prompt templates to **Claude Code Skills** for better integration, consistency, and maintainability.

## Old Implementation (DEPRECATED)

**Location:** `execution/subagents/prompts/`
- `reviewer_prompt.md` - Prompt template for reviewer
- `documenter_prompt.md` - Prompt template for documenter

**How it worked:**
1. Orchestrator read prompt template from `execution/subagents/prompts/`
2. Manually injected variables (script_path, learnings, etc.)
3. Spawned generic Task agent with prompt
4. Task agent executed and returned results

**Issues with old approach:**
- Prompt templates were disconnected from directives (violated DOE architecture)
- Manual variable injection was error-prone
- No built-in tool restrictions or access controls
- Harder to discover and invoke consistently

## New Implementation (CURRENT)

**Location:** `.claude/skills/`
- `reviewer-subagent/SKILL.md` - Claude Code Skill for reviewer
- `documenter-subagent/SKILL.md` - Claude Code Skill for documenter

**How it works:**
1. Orchestrator invokes: `Skill(skill="reviewer-subagent", args="script_path=...")`
2. Claude Code automatically spawns forked context sub-agent
3. Sub-agent reads its directive from `directives/` folder
4. Tool restrictions and access controls configured in skill YAML
5. Returns structured results to orchestrator

**Benefits of new approach:**
- ✅ Skills reference directives (maintains DOE separation)
- ✅ Automatic context forking with configurable inheritance
- ✅ Built-in tool restrictions via `allowed-tools` in YAML
- ✅ Better discoverability (Claude automatically knows when to use them)
- ✅ Model selection configured in skill (Claude Opus 4.5)
- ✅ Cleaner invocation via Skill tool

## Migration Path

**All references updated:**
- ✅ `CLAUDE.md` - Sub-agent sections updated
- ✅ `directives/review_execution_script.md` - References new skill
- ✅ `directives/update_directives.md` - References new skill
- ✅ `.claude/skills/reviewer-subagent/SKILL.md` - Created
- ✅ `.claude/skills/documenter-subagent/SKILL.md` - Created

**Old files marked deprecated:**
- `execution/subagents/documenter.py.deprecated` (was Python script)
- `execution/subagents/reviewer.py.deprecated` (was Python script)
- `execution/subagents/prompts/` (now obsolete)

## Invocation Examples

**Old way (DEPRECATED):**
```python
# Manually read prompt template
prompt = read_file("execution/subagents/prompts/reviewer_prompt.md")
# Inject variables
prompt = prompt.replace("{script_path}", "execution/script.py")
# Spawn task agent
Task(prompt=prompt, subagent_type="general-purpose")
```

**New way (CURRENT):**
```python
# Simply invoke the skill
Skill(skill="reviewer-subagent", args="script_path=execution/script.py")
# Claude Code handles context forking, directive loading, tool restrictions
```

## When to Remove Old Files

The old prompt templates in `execution/subagents/prompts/` can be safely deleted once:
1. All team members have updated to using skills
2. No legacy scripts reference the old templates
3. All documentation references have been updated (✅ DONE)

**Status:** Ready for deletion. No longer referenced in any active documentation.
