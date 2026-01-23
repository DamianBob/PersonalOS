---
description: Implementation tracker for Telegram personal agent system
triggers: ["telegram agent", "telegram bot", "mobile interface", "implementation status"]
inputs: Implementation progress updates, code completion status
outputs: Current state of Telegram agent development
telegram_enabled: false
---

# Telegram Agent Implementation Tracker

## Overview

This directive tracks the implementation of a personal Telegram bot that serves as a mobile interface to local agentic workflows. The agent dynamically discovers available tools by scanning directive files.

**Status**: 🚧 In Progress
**Started**: 2026-01-03
**Current Phase**: Initial Setup

---

## Architecture Summary

The Telegram agent follows the 3-layer architecture:

1. **Telegram Layer**: Receives messages via Modal webhook
2. **Orchestration Layer**: Claude-powered command parsing + tool discovery
3. **Execution Layer**: Runs existing Python scripts from `execution/`
4. **Response Layer**: Formats results for Telegram

**Key Innovation**: No hardcoded tools - everything is discovered from directive YAML frontmatter.

---

## Implementation Checklist

### Phase 1: Foundation Setup ✅ / ⏳ / ❌

- [ ] **1.1** Create Telegram Bot with BotFather
  - [ ] Register bot and get API token
  - [ ] Get user ID for whitelist
  - [ ] Store credentials securely

- [ ] **1.2** Create project structure
  - [ ] Create `telegram_agent/` folder
  - [ ] Create `__init__.py`
  - [ ] Set up basic imports

- [ ] **1.3** Set up Modal environment
  - [ ] Install Modal CLI (`pip install modal`)
  - [ ] Authenticate with Modal (`modal setup`)
  - [ ] Create Modal app skeleton

### Phase 2: Core Components ⏳

- [ ] **2.1** Tool Discovery System (`tool_discovery.py`)
  - [ ] YAML frontmatter parser
  - [ ] ToolDefinition dataclass
  - [ ] Tool caching mechanism
  - [ ] Tools summary generator for Claude
  - [ ] Test with existing directives

- [ ] **2.2** Command Parser (`command_parser.py`)
  - [ ] Claude API integration (using Opus 4.5)
  - [ ] Intent matching logic
  - [ ] Parameter extraction
  - [ ] Multi-turn clarification support
  - [ ] Test with sample inputs

- [ ] **2.3** Workflow Executor (`workflow_executor.py`)
  - [ ] Subprocess execution with timeout
  - [ ] Command builder from templates
  - [ ] Progress streaming
  - [ ] Deliverable extraction (regex)
  - [ ] Error handling

- [ ] **2.4** State Manager (`state_manager.py`)
  - [ ] ConversationState dataclass
  - [ ] Modal Dict integration
  - [ ] Local fallback for testing
  - [ ] Stale state detection
  - [ ] State cleanup

- [ ] **2.5** Response Formatter (`response_formatter.py`)
  - [ ] Success message formatting
  - [ ] Error message formatting
  - [ ] Progress update formatting
  - [ ] Markdown escaping for Telegram
  - [ ] URL/deliverable highlighting

### Phase 3: Integration ⏳

- [ ] **3.1** Webhook Handler (`webhook_handler.py`)
  - [ ] Telegram update parsing
  - [ ] User ID whitelist enforcement
  - [ ] Special command handling (/start, /tools, /cancel, /refresh)
  - [ ] Natural language flow orchestration
  - [ ] Clarification flow management
  - [ ] Tool execution coordination
  - [ ] Telegram API message sending

- [ ] **3.2** Modal Application (`main.py`)
  - [ ] Modal app configuration
  - [ ] Container image with dependencies
  - [ ] Directory mounts (directives, execution)
  - [ ] Secrets configuration
  - [ ] Webhook endpoint
  - [ ] Health check endpoint
  - [ ] Webhook registration CLI

### Phase 4: Directive Updates ⏳

- [ ] **4.1** Add YAML frontmatter to existing directives
  - [ ] Template creation
  - [ ] Update `scrape_leads.md`
  - [ ] Update `create_proposal.md`
  - [ ] Update `gmaps_lead_generation.md`
  - [ ] Update `instantly_autoreply.md`
  - [ ] Update `jump_cut_vad.md`
  - [ ] Update `upwork_scrape_apply.md`

- [ ] **4.2** Test each directive's discoverability
  - [ ] Verify YAML parsing
  - [ ] Test trigger matching
  - [ ] Validate parameter extraction
  - [ ] Confirm script execution paths

### Phase 5: Deployment ⏳

- [ ] **5.1** Configure Modal secrets
  - [ ] TELEGRAM_BOT_TOKEN
  - [ ] TELEGRAM_USER_ID
  - [ ] ANTHROPIC_API_KEY
  - [ ] APIFY_API_TOKEN
  - [ ] GOOGLE_APPLICATION_CREDENTIALS_JSON
  - [ ] Other workflow-specific secrets

- [ ] **5.2** Deploy to Modal
  - [ ] Initial deployment (`modal deploy`)
  - [ ] Register webhook with Telegram
  - [ ] Test health endpoint
  - [ ] Verify tool discovery

- [ ] **5.3** End-to-End Testing
  - [ ] Test /start command
  - [ ] Test /tools command
  - [ ] Test simple workflow (all params provided)
  - [ ] Test clarification flow (missing params)
  - [ ] Test error handling
  - [ ] Test progress updates
  - [ ] Test deliverable extraction

### Phase 6: Documentation & Polish ⏳

- [ ] **6.1** Create usage documentation
  - [ ] User guide for Telegram commands
  - [ ] Example conversations
  - [ ] Troubleshooting guide

- [ ] **6.2** Create developer documentation
  - [ ] How to add new tools
  - [ ] YAML frontmatter reference
  - [ ] Testing procedures
  - [ ] Deployment guide

- [ ] **6.3** Invoke Reviewer sub-agent
  - [ ] Review all Python modules
  - [ ] Address security concerns
  - [ ] Optimize performance
  - [ ] Improve error handling

- [ ] **6.4** Invoke Documenter sub-agent
  - [ ] Capture learnings
  - [ ] Update this directive
  - [ ] Log to changelog

---

## File Structure

```
project/
├── telegram_agent/
│   ├── __init__.py                    [STATUS: Not created]
│   ├── main.py                        [STATUS: Not created]
│   ├── webhook_handler.py             [STATUS: Not created]
│   ├── tool_discovery.py              [STATUS: Not created]
│   ├── command_parser.py              [STATUS: Not created]
│   ├── workflow_executor.py           [STATUS: Not created]
│   ├── state_manager.py               [STATUS: Not created]
│   ├── response_formatter.py          [STATUS: Not created]
│   └── security.py                    [STATUS: Optional/Future]
│
├── directives/
│   ├── telegram_agent_implementation.md   [STATUS: Created - this file]
│   ├── scrape_leads.md                    [STATUS: Needs YAML frontmatter]
│   ├── create_proposal.md                 [STATUS: Needs YAML frontmatter]
│   ├── gmaps_lead_generation.md           [STATUS: Needs YAML frontmatter]
│   ├── instantly_autoreply.md             [STATUS: Needs YAML frontmatter]
│   ├── jump_cut_vad.md                    [STATUS: Needs YAML frontmatter]
│   └── upwork_scrape_apply.md             [STATUS: Needs YAML frontmatter]
│
└── execution/                         [STATUS: Existing scripts, no changes needed]
```

---

## Dependencies

### Python Packages (for Modal image)

```
anthropic          # Claude API for command parsing
httpx              # Async HTTP client for Telegram API
pyyaml             # YAML frontmatter parsing
apify-client       # Existing workflow dependency
gspread            # Existing workflow dependency
google-auth        # Existing workflow dependency
python-dotenv      # Environment management
```

### External Services

- **Modal**: Serverless compute + webhook hosting
- **Telegram Bot API**: Message interface
- **Anthropic API**: Claude Opus 4.5 for command parsing
- **Existing APIs**: Apify, Google Sheets, etc. (unchanged)

---

## Security Configuration

### Required Secrets (Modal)

```bash
TELEGRAM_BOT_TOKEN=<from BotFather>
TELEGRAM_USER_ID=<your numeric user ID>
ANTHROPIC_API_KEY=<Anthropic API key>
APIFY_API_TOKEN=<existing>
GOOGLE_APPLICATION_CREDENTIALS_JSON=<existing service account JSON>
```

### User Whitelist

Only the specified `TELEGRAM_USER_ID` can interact with the bot. All other users are silently ignored.

---

## Cost Estimates

| Component | Cost |
|-----------|------|
| Modal compute (free tier) | $0 (up to $30/month free) |
| Claude API (command parsing, ~50 req/day) | ~$3/month |
| Existing workflow costs | Variable (unchanged) |
| **Total bot overhead** | **~$3/month** |

The bot itself adds minimal cost. Actual expenses come from workflow executions (Apify, etc.).

---

## Testing Strategy

### Local Testing (Before Modal)

1. Create mock directives with YAML frontmatter
2. Test `tool_discovery.py` YAML parsing
3. Test `command_parser.py` with sample inputs
4. Test `workflow_executor.py` with dummy scripts
5. Test `state_manager.py` conversation flow

### Integration Testing (Modal + ngrok)

1. Deploy to Modal staging
2. Use ngrok to expose local Telegram webhook
3. Test full end-to-end flows
4. Verify error handling
5. Test edge cases (timeouts, missing params, etc.)

### Production Testing

1. Deploy to Modal production
2. Register production webhook
3. Test with real workflows (start with cheap ones)
4. Monitor logs for errors
5. Iterate based on real usage

---

## Known Constraints & Decisions

### Design Decisions

1. **No hardcoded tools**: Everything discovered from directives
2. **Claude for parsing**: More flexible than regex/NLU libraries
3. **Modal for hosting**: Serverless, zero maintenance
4. **Markdown formatting**: Telegram's MarkdownV2 for rich output
5. **60-second tool cache**: Balance between freshness and performance
6. **5-minute conversation timeout**: Prevent stale clarification flows

### Limitations

1. **Single user only**: Whitelist enforced (multi-user = future enhancement)
2. **No file uploads**: Text-only inputs (future enhancement)
3. **No scheduled jobs**: Manual triggers only (cron support possible)
4. **No approval workflows**: Executes immediately (could add confirmation)
5. **Limited to existing scripts**: Can't create new workflows on-the-fly

### Error Handling Strategy

- **Unknown tool**: Suggest /tools command
- **Missing params**: Multi-turn clarification
- **Script timeout**: Report timeout, suggest retry
- **Script error**: Show truncated error (500 chars max)
- **API failures**: Retry with exponential backoff (future)

---

## Current Blockers

None - ready to begin implementation.

---

## Next Steps for New Claude Instance

If you're picking up this implementation:

1. Read this directive to understand current status
2. Check the checklist above - look for incomplete items
3. Start with the next uncompleted phase
4. Update this directive as you make progress
5. Invoke Reviewer after completing major components
6. Invoke Documenter after discovering new patterns

**Where to start if nothing is done**: Begin with Phase 1.1 (BotFather setup) and create the telegram_agent/ folder structure.

**Where to start if partially complete**: Check the checklist and file status table above.

---

## Learnings & Discoveries

### [2026-01-03] Initial Planning

- Decided to use Claude Opus 4.5 for command parsing (best model available)
- Modal's free tier ($30/month) easily covers compute needs
- YAML frontmatter approach allows dynamic tool discovery without code changes
- Conversation state in Modal Dict enables multi-turn clarification across invocations

---

## Changelog

### 2026-01-03 - Initial Creation
- Created implementation tracker directive
- Defined 6-phase rollout plan
- Documented architecture and dependencies
- Established testing strategy

