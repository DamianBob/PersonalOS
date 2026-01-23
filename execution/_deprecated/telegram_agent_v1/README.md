
# Telegram Personal Agent

A mobile interface to your local agentic workflows via Telegram. The agent dynamically discovers available tools by scanning directive YAML frontmatter, making it self-updating as you add new workflows.

## Quick Start

### 1. Prerequisites

- Python 3.11+
- Modal account ([sign up](https://modal.com))
- Telegram account
- Anthropic API key (for Claude)
- Existing workflow credentials (Apify, Google, etc.)

### 2. Install Dependencies

```bash
cd telegram_agent
pip install -r requirements.txt
```

### 3. Set Up Modal

```bash
# Install Modal CLI
pip install modal

# Authenticate
modal setup
```

### 4. Configure Secrets

Create a Modal secret with all required credentials:

```bash
modal secret create telegram-agent-secrets \
  TELEGRAM_BOT_TOKEN=your_bot_token_from_botfather \
  TELEGRAM_USER_ID=your_numeric_telegram_id \
  ANTHROPIC_API_KEY=your_anthropic_api_key \
  APIFY_API_TOKEN=your_apify_token \
  GOOGLE_CLIENT_ID=your_google_client_id \
  GOOGLE_CLIENT_SECRET=your_google_client_secret
```

**Getting these values:**

- **TELEGRAM_BOT_TOKEN**: Message [@BotFather](https://t.me/BotFather) on Telegram, create a bot with `/newbot`
- **TELEGRAM_USER_ID**: Message your bot, then visit `https://api.telegram.org/botYOUR_BOT_TOKEN/getUpdates` to see your user ID
- **ANTHROPIC_API_KEY**: Get from [Anthropic Console](https://console.anthropic.com/)
- **Others**: Already in your `.env` file

### 5. Deploy to Modal

```bash
modal deploy main.py
```

This will:
- Build the container image
- Deploy the webhook endpoint
- Deploy the health check endpoint
- Show you the webhook URL

### 6. Register Webhook

```bash
modal run main.py
```

This registers your Modal webhook URL with Telegram.

### 7. Test It!

Message your bot on Telegram:

```
/start
```

You should get a welcome message. Try:

```
scrape 50 plumber leads in austin tx
```

---

## Architecture

```
┌─────────────┐
│  Telegram   │  User sends message via phone
└──────┬──────┘
       │
       ▼
┌─────────────────────────────┐
│  Modal Webhook              │  Receives Telegram update
│  (webhook_handler.py)       │
└──────┬──────────────────────┘
       │
       ▼
┌─────────────────────────────┐
│  Tool Discovery             │  Scans directives/ for YAML frontmatter
│  (tool_discovery.py)        │
└──────┬──────────────────────┘
       │
       ▼
┌─────────────────────────────┐
│  Command Parser (Claude)    │  Matches intent → tool + params
│  (command_parser.py)        │
└──────┬──────────────────────┘
       │
       ▼
┌─────────────────────────────┐
│  Workflow Executor          │  Runs Python scripts from execution/
│  (workflow_executor.py)     │
└──────┬──────────────────────┘
       │
       ▼
┌─────────────────────────────┐
│  Response Formatter         │  Formats results for Telegram
│  (response_formatter.py)    │
└──────┬──────────────────────┘
       │
       ▼
┌─────────────┐
│  Telegram   │  User receives formatted result
└─────────────┘
```

---

## Adding New Tools

The agent automatically discovers new tools from directive files. To add a tool:

### 1. Create a directive file in `directives/`

Use this template:

```yaml
---
tool_id: my_tool
name: My Tool Name
description: >
  What this tool does in 1-2 sentences.
triggers:
  - "trigger phrase 1"
  - "trigger phrase 2"
  - "trigger phrase 3"
parameters:
  - name: param_name
    type: string
    required: true
    description: "What this parameter does"
    examples: ["example1", "example2"]
execution:
  script: execution/my_script.py
  timeout: 300
  args_template: >
    --param_name "{param_name}"
output:
  type: url
  pattern: "https://example\\.com/[^\\s]+"
  description: "What the tool returns"
cost_estimate: "$X per Y"
telegram_enabled: true
---

# Tool Documentation

[Your existing documentation here]
```

### 2. Create the execution script (if needed)

The script referenced in `execution.script` should:
- Accept parameters via command-line arguments
- Print progress to stdout
- Print the final deliverable (URL, file path, etc.) to stdout
- Exit with code 0 on success, non-zero on failure

### 3. Test locally (optional)

```bash
python3 execution/my_script.py --param_name "test"
```

### 4. Deploy

```bash
modal deploy main.py
```

The agent will automatically discover the new tool (within 60 seconds due to caching).

### 5. Refresh (optional)

Send `/refresh` to your bot to force immediate re-discovery.

---

## Available Commands

- `/start` - Welcome message and instructions
- `/tools` - List all available tools
- `/cancel` - Cancel current clarification flow
- `/refresh` - Force refresh tool discovery cache

---

## How It Works

### Dynamic Tool Discovery

The agent never hardcodes tool definitions. Instead:

1. On startup and every 60 seconds, it scans `directives/*.md`
2. Extracts YAML frontmatter from each file
3. Builds a tool registry with triggers, parameters, and execution details
4. Uses this registry to generate Claude's system prompt

This means you can add new tools without modifying agent code!

### Intelligent Command Parsing

When you send a message:

1. Agent checks if you're in a multi-turn clarification flow
2. If not, sends your message + tool registry to Claude Opus 4.5
3. Claude matches your intent to a tool and extracts parameters
4. If parameters are missing, Claude asks clarifying questions
5. Once all params are collected, agent executes the script

### Workflow Execution

Scripts run in Modal's sandboxed environment:

1. Agent builds command from `args_template` and your parameters
2. Executes script with subprocess, streaming stdout/stderr
3. Sends progress updates to Telegram for key milestones
4. Extracts deliverable (URL, file path) using regex pattern
5. Formats result and sends to Telegram

---

## Security

- **User Whitelist**: Only your `TELEGRAM_USER_ID` can use the bot
- **Secrets in Modal**: All API keys encrypted in Modal's secret store
- **Timeout Protection**: All executions have max timeout (default 5 min)
- **No Code Injection**: Parameters are escaped before shell execution

---

## Cost Estimates

| Component | Cost |
|-----------|------|
| Modal compute (free tier) | $0 (up to $30/month free) |
| Claude API (command parsing) | ~$0.06 per request (Opus 4.5) |
| Workflow costs (Apify, etc.) | Varies by tool |

**Monthly estimate** (50 requests/day):
- Modal: $0 (within free tier)
- Claude: ~$90/month (50 req/day × 30 days × $0.06)
- Workflows: Variable

**Cost optimization:**
- Use cheaper Claude model (Sonnet instead of Opus): ~10x reduction
- Reduce tool discovery frequency: Minimal impact
- Cache common queries: Future enhancement

---

## Troubleshooting

### Bot doesn't respond

1. Check webhook is registered:
   ```bash
   curl https://api.telegram.org/botYOUR_TOKEN/getWebhookInfo
   ```

2. Check Modal logs:
   ```bash
   modal app logs telegram-personal-agent
   ```

3. Verify secrets are set:
   ```bash
   modal secret list
   ```

### "Tool not found"

1. Check directive has YAML frontmatter
2. Send `/refresh` to force cache refresh
3. Verify `telegram_enabled: true` in frontmatter

### Script execution fails

1. Check script exists at path in directive
2. Test script locally:
   ```bash
   python3 execution/script.py --arg "value"
   ```
3. Check Modal logs for detailed error

### Webhook registration fails

1. Verify `TELEGRAM_BOT_TOKEN` is correct
2. Check you're using Modal's generated URL
3. Try deleting webhook first:
   ```bash
   modal run main.py::unset_webhook
   ```

---

## Development

### Local Testing (without Modal)

You can test components locally before deploying:

```python
from tool_discovery import ToolDiscovery
from command_parser import CommandParser

# Test tool discovery
discovery = ToolDiscovery("../directives")
tools = discovery.discover_tools()
print(f"Found {len(tools)} tools")
print(discovery.get_tools_summary())

# Test command parsing
parser = CommandParser(discovery)
result = parser.parse("scrape 100 plumber leads in austin")
print(result)
```

### Debugging

Enable detailed logging:

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

### Testing with ngrok

For webhook testing without deploying:

1. Install ngrok: `brew install ngrok`
2. Expose local server: `ngrok http 8000`
3. Register ngrok URL with Telegram
4. Run local webhook server

---

## Future Enhancements

- [ ] Multi-user support (remove whitelist, add user management)
- [ ] File uploads (handle images, PDFs as tool inputs)
- [ ] Scheduled jobs (cron-like triggers via Modal)
- [ ] Approval workflows (confirm before expensive operations)
- [ ] Cost tracking (log and report per-tool costs)
- [ ] Rich media (send images, documents from workflows)
- [ ] Conversation memory (remember context across sessions)

---

## Support

For issues or questions:
1. Check logs: `modal app logs telegram-personal-agent`
2. Review this README
3. Check directive YAML frontmatter format
4. Test script execution locally

---

## License

Proprietary - for personal use only.
