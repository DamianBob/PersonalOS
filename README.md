# Agentic Workflows

**Automated workflow system built on the 3-layer architecture (Directives, Orchestration, Execution)**

## How This System Works

This workspace uses **CLAUDE.md as the automatic system prompt** for all Claude Code instances. This ensures every agent follows the same architectural principles without manual setup.

### The 3-Layer Architecture

**Layer 1: Directives** (`directives/`)
- Natural language SOPs that tell the agent WHAT to do
- Each directive has YAML frontmatter for discovery
- Triggers: Keywords that activate the directive
- Inputs/Outputs: Clear specifications

**Layer 2: Orchestration** (The AI Agent)
- You're reading this as the orchestrator
- Your job: Read directives, call execution tools, handle errors
- You DON'T write code yourself - you call deterministic scripts

**Layer 3: Execution** (`execution/`)
- Deterministic Python scripts that DO the work
- Handle API calls, data processing, file operations
- Reliable, testable, fast

### Why This Architecture?

**LLMs are probabilistic. Business logic is deterministic.**

If you do everything yourself, errors compound: 90% accuracy per step = 59% success over 5 steps. The solution is to push complexity into deterministic code, so you (the agent) just focus on decision-making.

## Automatic CLAUDE.md Loading

**New Claude Code instances in this workspace automatically load CLAUDE.md.**

This is configured in:
- `.vscode/settings.json` - VSCode Extension workspace settings
- `.clauderc` - Workspace-level configuration

**You don't need to copy-paste CLAUDE.md anymore.** Just open a new instance and start working.

## Available Directives

To see all available directives, check `directives/` directory. Each has frontmatter showing:
- `description`: What it does
- `triggers`: Keywords that activate it
- `inputs`: What you need to provide
- `outputs`: What gets delivered

Example:
```bash
head -10 directives/*.md
```

## Sub-Agents (Reviewer & Documenter)

The system uses specialized sub-agents with fresh context:

**Reviewer Agent** - Automatic quality gate
- Zero context contamination (fresh eyes)
- Reviews scripts after creation/modification
- Invoked automatically by orchestrator
- Returns structured findings with severity levels

**Documenter Agent** - Captures learnings
- Updates directives after self-annealing
- Logs changes to `Changelog/YYYY-MM-DD.md`
- Invoked after discovering new information

## File Organization

```
.
├── directives/          # Layer 1: SOPs (WHAT to do)
├── execution/           # Layer 3: Python scripts (HOW to do it)
│   ├── subagents/      # Reviewer & Documenter prompts
│   ├── rule_engine/    # Reusable components
│   ├── sheet_operations/
│   └── utils/
├── templates/           # JSON templates for workflows
├── Changelog/           # Daily changelog files (audit trail)
├── .tmp/               # Temporary files (never commit)
├── .vscode/            # Workspace settings (COMMIT THIS)
├── .clauderc           # Claude config (COMMIT THIS)
├── CLAUDE.md           # Main system prompt
├── AGENTS.md           # Agent instructions (mirror of CLAUDE.md)
└── GEMINI.md           # Gemini variant (mirror of CLAUDE.md)
```

**Important:**
- Deliverables live in cloud services (Google Sheets, Slides, etc.)
- Local files are only for processing
- Everything in `.tmp/` can be deleted and regenerated

## Current Workflows

### 1. Organize Google Sheet (`directives/organize_sheet.md`)

**Triggers:** "organize sheet", "clean up sheet", "delete rows", "sort sheet"

**Usage:**
```bash
python3 execution/organize_sheet.py \
  --sheet_url "https://docs.google.com/spreadsheets/d/YOUR_ID/edit" \
  --rules templates/clean_leads.json \
  --dry_run  # Preview first
```

**What it does:**
- Deletes rows based on complex conditions
- Sorts by multiple columns
- Creates automatic backups
- Supports 22 operators (is_empty, contains_any, older_than_days, etc.)

**Templates available:**
- `templates/clean_leads.json` - Remove empty emails, keep only Founders/Owners
- `templates/organize_leads_full.json` - Comprehensive cleanup
- `templates/simple_sort.json` - Basic sorting

## How to Add New Workflows

1. **Create directive** in `directives/your_workflow.md`
   - Include YAML frontmatter
   - Document inputs, outputs, edge cases

2. **Build execution script** in `execution/your_script.py`
   - Keep it deterministic
   - Handle errors gracefully
   - Add comprehensive docstrings

3. **Test thoroughly**
   - Create test file in `execution/test_your_script.py`
   - Test edge cases (None, empty, malformed input)

4. **Invoke Reviewer** (automatic)
   - System will automatically review your script
   - Address Critical and High Priority issues

5. **Document learnings**
   - Update directive if anything changed
   - Add changelog entry in `Changelog/YYYY-MM-DD.md`

## Self-Annealing Loop

When errors occur:
1. Fix the script
2. **Reviewer agent** verifies fix quality (automatic)
3. Test the fix
4. **Documenter agent** updates directive with new learnings
5. System is now stronger

## Safety & Security

- **$5 cost threshold**: Confirm before expensive API calls
- **Credentials**: Never modify API keys without approval
- **Secrets**: Always in `.env`, never hardcoded
- **Changelog**: All directive updates logged
- **Backups**: Always create before destructive operations

## Getting Started

1. Open VSCode in this workspace
2. Start a new Claude Code instance
3. It will automatically load CLAUDE.md
4. Ask to see available directives
5. Choose a workflow or create a new one

## Troubleshooting

**"Agent didn't follow CLAUDE.md"**
- Check `.vscode/settings.json` exists
- Verify VSCode Extension is latest version
- Try closing and reopening the workspace

**"Can't find directive for my task"**
- Check `directives/` folder
- Search for keywords in frontmatter
- Create new directive if needed

**"Script failed with unclear error"**
- Check `Changelog/` for recent changes
- Look for similar issues in past entries
- Invoke Reviewer for fresh perspective

## Contributing

When adding to this system:
1. Follow 3-layer architecture
2. Use proper directive frontmatter
3. Invoke sub-agents as needed
4. Document in changelog
5. Keep secrets in `.env`

## More Information

- **System Architecture**: See `CLAUDE.md` for complete framework
- **Agent Instructions**: See `AGENTS.md` (mirror of CLAUDE.md)
- **Changelog**: See `Changelog/` for implementation history
- **Directives**: See `directives/` for all available workflows
