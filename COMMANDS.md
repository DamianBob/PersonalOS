# Commands & Skills Reference

> This file documents all tools, skills, and commands in the Agentic Workflows system.
> **Maintainers:** Update this file when adding new tools or skills.

---

## Quick Reference

| Command | Type | Purpose |
|---------|------|---------|
| `/repurpose-content` | Skill | Generate LinkedIn posts from lead magnets |
| `/setup-voice` | Skill | Create voice profile from writing samples |
| `/fetch-doc` | Skill | Import documents from URLs |
| `/lead-magnet-creator` | Skill | Create evergreen lead magnets |
| `/reviewer-subagent` | Sub-Agent | Review scripts for quality |
| `/documenter-subagent` | Sub-Agent | Update directives with learnings |

---

## Skills (Claude Code)

### /repurpose-content
**Purpose:** Generate viral LinkedIn content from lead magnets using voice profile and SLAY framework.

**Usage:**
```
/repurpose-content [lead-magnet-file]
```

**Arguments:**
- `lead-magnet-file`: (Optional) Path to fetched lead magnet in `content/input/` directory

**Examples:**
```
/repurpose-content content/input/my-lead-magnet.md
/repurpose-content
```

**Triggers:**
- "make new content"
- "new content for linkedin"
- "use the lead magnets"
- "repurpose"
- "create linkedin posts"
- "generate posts from"
- "turn this into content"
- "content from lead magnet"
- "I need some new content"
- "let's make some content"
- "generate content"
- "linkedin content"

**Prerequisites:**
1. Voice profile at `content/voice-profile.md`
2. (If using lead magnet) Lead magnet in `content/input/` directory

**Output:** LinkedIn posts saved to `content/output/`

---

### /setup-voice
**Purpose:** Analyze writing samples to create a reusable voice profile for content generation.

**Usage:**
```
/setup-voice <path-to-linkedin-posts>
```

**Arguments:**
- `path-to-linkedin-posts`: Text file with LinkedIn posts (separated by `---`)

**Examples:**
```
/setup-voice linkedin-posts.txt
/setup-voice content/my-posts.txt
```

**Triggers:**
- "setup voice"
- "create voice profile"
- "analyze my writing"
- "learn my voice"
- "voice from posts"
- "analyze linkedin posts"
- "analyze my posts"
- "create a profile from my writing"

**Output:** `content/voice-profile.md`

---

### /fetch-doc
**Purpose:** Fetch and convert web documents (Google Docs, PDFs, articles) to markdown.

**Usage:**
```
/fetch-doc <url>
```

**Arguments:**
- `url`: URL of document to fetch

**Examples:**
```
/fetch-doc https://docs.google.com/document/d/1ABC123.../edit
/fetch-doc https://example.com/article.pdf
```

**Triggers:**
- "fetch this document"
- "grab this lead magnet"
- "download this"
- "get this article"
- "import from url"
- "fetch from google docs"
- "get this pdf"

**Supported Sources:**
- Google Docs (`https://docs.google.com/document/d/...`)
- PDF files (direct `.pdf` links)
- Web articles (HTML pages)

**Output:** Markdown file saved to `content/input/[document-name].md`

---

### /lead-magnet-creator
**Purpose:** Create evergreen lead magnets (checklists, blueprints, maps, tests, guides) for content marketing.

**Usage:**
```
/lead-magnet-creator
```

**Triggers:**
- "create a lead magnet"
- "make a checklist"
- "create a blueprint"
- "build a diagnostic"
- "make a test"
- "create downloadable resource"
- "gated content"

**Lead Magnet Types:**
| Category | Types |
|----------|-------|
| Diagnostic | Map, Blueprint, Checklist, Test |
| Educational | Guide, Playbook, Toolkit, Glossary |
| Interactive | Calculator, Scorecard, Decision Matrix |
| Templates | Swipe File, Template Pack, Script Library |

**Output:** Comprehensive lead magnet document

---

## Sub-Agent Skills

### /reviewer-subagent
**Purpose:** Independent code review with zero context contamination.

**Usage:**
```
/reviewer-subagent script_path=execution/script.py
```

**When Invoked Automatically:**
- After creating new scripts in `execution/`
- After modifying existing scripts (>10 lines changed)
- Before deploying webhooks or production tools
- After fixing bugs (post-fix verification)

**Review Dimensions:**
1. Efficiency - Performance bottlenecks, optimizations
2. Effectiveness - Correctness, edge cases, validation
3. Security - API key handling, input sanitization
4. Code Quality - Readability, error handling
5. Best Practices - Pythonic patterns, standards
6. Architecture - Separation of concerns, modularity

**Output:** Structured review saved to `.tmp/review_[script-name]_[timestamp].md`

---

### /documenter-subagent
**Purpose:** Update directives to reflect script changes and learnings from self-annealing.

**Usage:**
```
/documenter-subagent directive=scrape_leads context="discovered rate limit of 100/min"
```

**When to Invoke:**
- After completing self-annealing cycle
- After discovering new info not in directive
- After handling undocumented edge cases
- When API behavior differs from expectations
- After optimizing a workflow

**Access:**
- READ: All files
- WRITE: Only `directives/*.md` and `Changelog/*.md`

**Output:** Updated directive + changelog entry in `Changelog/YYYY-MM-DD.md`

---

## Execution Scripts

### Google Sheets Tools

#### read_sheet.py
Read data from Google Sheet to JSON.
```bash
python3 execution/read_sheet.py --sheet_url "URL" --output ".tmp/data.json"
```

#### update_sheet.py
Upload JSON data to Google Sheet.
```bash
python3 execution/update_sheet.py --sheet_url "URL" --json_path ".tmp/data.json"
```

#### append_to_sheet.py
Append rows to existing Google Sheet.
```bash
python3 execution/append_to_sheet.py --sheet_url "URL" --json_path ".tmp/new_rows.json"
```

#### organize_sheet.py
Organize Google Sheet with rule-based operations.
```bash
python3 execution/organize_sheet.py --sheet_url "URL" --interactive
```

#### split_sheet.py
Split Google Sheet into multiple sheets based on criteria.
```bash
python3 execution/split_sheet.py --sheet_url "URL" --column "Status"
```

---

### Lead Generation Tools

#### scrape_apify.py
Scrape leads using Apify's leads-finder actor.
```bash
python3 execution/scrape_apify.py \
    --query "marketing agency" \
    --location "new york" \
    --max_items 100 \
    --job_titles "CEO,Founder" \
    --company_keywords "agency,marketing"
```

#### scrape_apify_parallel.py
Parallel scraping across multiple queries/locations.
```bash
python3 execution/scrape_apify_parallel.py \
    --queries "agency,consultancy" \
    --locations "new york,los angeles" \
    --max_items 50
```

#### scrape_google_maps.py
Scrape business leads from Google Maps.
```bash
python3 execution/scrape_google_maps.py \
    --query "restaurants" \
    --location "chicago" \
    --max_items 200
```

#### gmaps_lead_pipeline.py
Full pipeline: scrape + process + sheet upload.
```bash
python3 execution/gmaps_lead_pipeline.py \
    --query "plumbers" \
    --location "miami" \
    --sheet_url "URL"
```

#### enrich_emails.py
Enrich missing emails using AnyMailFinder API.
```bash
python3 execution/enrich_emails.py --sheet_url "URL" --max_enrichments 100
```

---

### SmartLead Campaign Tools

#### smartlead_generate_copy.py
Generate email copy using Claude AI.
```bash
python3 execution/smartlead_generate_copy.py \
    --campaign_description "Outreach to tech startup CTOs" \
    --target_audience "CTOs of Series A startups" \
    --value_proposition "Free API security audit" \
    --num_followups 2 \
    --tone "professional but friendly"
```

#### smartlead_create_campaign.py
Create SmartLead campaign with email sequences.
```bash
python3 execution/smartlead_create_campaign.py \
    --campaign_name "Q1 Outreach - Tech Startups" \
    --csv_path "leads.csv" \
    --region "US Eastern" \
    --schedule_days "Monday,Tuesday,Wednesday,Thursday,Friday" \
    --schedule_start_hour 9 \
    --schedule_end_hour 17 \
    --sequences_file "generated_copy.json" \
    --daily_limit 30
```

---

### Data Processing Tools

#### casualize_first_names_batch.py
Convert formal names to casual versions.
```bash
python3 execution/casualize_first_names_batch.py --sheet_url "URL" --column "First Name"
```

#### casualize_city_names_batch.py
Convert full city names to short forms.
```bash
python3 execution/casualize_city_names_batch.py --sheet_url "URL" --column "City"
```

#### casualize_company_names_batch.py
Shorten company names for personalization.
```bash
python3 execution/casualize_company_names_batch.py --sheet_url "URL" --column "Company"
```

---

### Document & Content Tools

#### fetch_doc.py
Fetch Google Docs and save as markdown.
```bash
python3 execution/fetch_doc.py "https://docs.google.com/document/d/DOC_ID/edit"
```
**Output:** `content/input/[document-title].md`

---

### Utility Tools

#### notify_complete.py
Play notification sound when tasks complete.
```bash
python3 execution/notify_complete.py          # Default "Glass" sound
python3 execution/notify_complete.py "Funk"   # Custom sound
```

**Available Sounds:** Basso, Blow, Bottle, Frog, Funk, Glass, Hero, Morse, Ping, Pop, Purr, Sosumi, Submarine, Tink

---

## Directives Reference

| Directive | Triggers | Description |
|-----------|----------|-------------|
| `smartlead_campaigns.md` | "create smartlead campaign", "send cold emails", "smartlead" | Create cold email campaigns |
| `organize_sheet.md` | (tool_id based) | Organize Google Sheet with rules |
| `repurpose_content.md` | "make new content", "repurpose", "linkedin posts" | Generate LinkedIn content |
| `setup_voice.md` | "setup voice", "create voice profile", "learn my voice" | Create voice profile |
| `fetch_lead_magnet.md` | "fetch this document", "import from url" | Fetch documents from URLs |
| `notify_task_completion.md` | "task finished", "notify user" | Play completion sounds |
| `review_execution_script.md` | (sub-agent) | Code review process |
| `update_directives.md` | "update directives", "documenter" | Directive update process |

---

## Environment Variables Required

```env
# Google APIs
GOOGLE_APPLICATION_CREDENTIALS=credentials.json

# Apify (Lead Generation)
APIFY_API_TOKEN=your_token

# SmartLead (Email Campaigns)
SMARTLEAD_API_KEY=your_key

# AnyMailFinder (Email Enrichment)
ANYMAILFINDER_API_KEY=your_key

# Anthropic (AI Features)
ANTHROPIC_API_KEY=your_key
```

---

## File Structure

```
Agentic Workflows/
├── .claude/skills/           # Claude Code skills
│   ├── repurpose-content/
│   ├── setup-voice/
│   ├── fetch-doc/
│   ├── lead-magnet-creator/
│   ├── reviewer-subagent/
│   └── documenter-subagent/
├── directives/               # SOPs in Markdown
├── execution/                # Python scripts
│   ├── subagents/           # Sub-agent implementations
│   ├── sheet_operations/    # Sheet operation modules
│   ├── templates/           # Email templates, etc.
│   └── utils/               # Shared utilities
├── content/
│   ├── input/               # Fetched documents
│   ├── output/              # Generated content
│   └── voice-profile.md     # Voice profile
├── Changelog/               # Daily changelog files
├── .tmp/                    # Temporary/intermediate files
├── CLAUDE.md                # Agent instructions
└── COMMANDS.md              # This file
```

---

## Adding New Tools/Skills

When creating new tools or skills:

1. **For Skills:** Add entry to this file under "Skills" section
2. **For Execution Scripts:** Add entry under "Execution Scripts"
3. **For Directives:** Add entry to "Directives Reference" table
4. **Update YAML frontmatter** in directive with `triggers` list
5. **Run Documenter** after completing implementation

### Template for New Skill Entry

```markdown
### /skill-name
**Purpose:** One-line description

**Usage:**
\`\`\`
/skill-name <required-arg> [optional-arg]
\`\`\`

**Triggers:**
- "trigger phrase 1"
- "trigger phrase 2"

**Output:** Description of output
```

### Template for New Script Entry

```markdown
#### script_name.py
One-line description.
\`\`\`bash
python3 execution/script_name.py --arg1 "value" --arg2 "value"
\`\`\`
```

---

*Last updated: 2026-01-22*
