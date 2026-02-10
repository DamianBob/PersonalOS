# Personal Assistant Dispatcher

A local, always-on personal assistant that runs entirely on your machine.

## Features

- **Local LLM**: Runs Qwen3-Coder via Ollama (no cloud dependency)
- **Telegram Interface**: Text and voice messages
- **Voice Transcription**: faster-whisper for local speech-to-text
- **Memory**: Obsidian vault for persistent knowledge storage
- **Auto-Discovery**: Automatically finds skills and directives from the DOE architecture
- **Safety**: Always confirms before paid API calls

## Quick Start

### Prerequisites

1. **Ollama** with Qwen3 model:
   ```bash
   ollama pull qwen3:30b-a3b-q4_K_M
   ```

2. **FFmpeg** (for voice transcription):
   - Windows: `choco install ffmpeg`
   - Mac: `brew install ffmpeg`
   - Linux: `apt install ffmpeg`

3. **Python 3.10+**

### Installation

```bash
cd dispatcher
pip install -r requirements.txt
```

### Configuration

Add these to your `.env` file:

```bash
# Already configured
TELEGRAM_BOT_TOKEN=xxx
TELEGRAM_USER_ID=xxx

# New for dispatcher
OLLAMA_BASE_URL=http://localhost:11434
QWEN_MODEL=qwen3:30b-a3b-q4_K_M
WHISPER_MODEL=base.en
```

### Running

```bash
# From project root
python -m dispatcher.main

# Or
cd dispatcher
python main.py
```

## Architecture

```
dispatcher/
├── main.py              # Entry point
├── config.py            # Configuration management
├── telegram/            # Telegram bot integration
│   ├── handler.py       # Message handling
│   ├── commands.py      # Slash commands
│   └── formatter.py     # Response formatting
├── voice/               # Voice processing
│   ├── download.py      # Telegram voice download
│   └── transcribe.py    # faster-whisper transcription
├── llm/                 # LLM integration
│   ├── ollama.py        # Ollama client
│   ├── qwen.py          # Tool-calling interface
│   └── prompts.py       # System prompts
├── discovery/           # Tool discovery
│   ├── skills.py        # .claude/skills/ scanner
│   ├── directives.py    # directives/ scanner
│   └── unified.py       # Unified tool registry
├── core/                # Core logic
│   ├── orchestrator.py  # Main brain
│   ├── state.py         # Conversation state
│   ├── executor.py      # Tool execution
│   └── confirmation.py  # Paid API gate
├── obsidian/            # Memory system
│   ├── vault.py         # Vault CRUD
│   ├── memory.py        # Conversation memory
│   ├── search.py        # Full-text search
│   └── templates.py     # Note templates
└── vault/               # Obsidian vault (auto-created)
```

## Usage

### Text Messages

Just send any message to your bot:
- "What tools do you have?"
- "Scrape 100 plumbers in Austin"
- "Remember: John's email is john@example.com"

### Voice Messages

Send a voice note - it will be transcribed and processed automatically.

### Commands

- `/help` - Show help
- `/tools` - List available tools
- `/status` - System status
- `/cancel` - Cancel pending action
- `/refresh` - Refresh tool discovery
- `/memory <query>` - Search memory (coming soon)

### Paid API Confirmation

Any tool that uses a paid API (Apify, SmartLead, etc.) will ask for confirmation:

```
Paid API call: GMaps Lead Pipeline
Parameters:
  query: plumbers in Austin TX
  count: 100

Reply 'yes' to proceed.
```

## Tool Discovery

The dispatcher automatically discovers:

1. **Skills** from `.claude/skills/*/SKILL.md`
2. **Directives** from `directives/*.md`

Both use YAML frontmatter for metadata:

```yaml
---
name: my-tool
description: Does something useful
triggers:
  - "do the thing"
  - "make it happen"
---
```

Tools are re-scanned every 60 seconds, so new tools appear automatically.

## Obsidian Vault

The memory system creates an Obsidian-compatible vault:

```
vault/
├── Daily/              # Daily notes
├── Conversations/      # Chat session logs
├── Entities/           # People, companies, projects
├── Learnings/          # Insights and discoveries
├── Pending/            # Tasks and reminders
└── Templates/          # Note templates
```

You can open this folder in Obsidian for a nice UI.

## Development

### Running Tests

```bash
cd dispatcher
pytest tests/ -v
```

### Adding New Tools

1. Create a directive in `directives/my_tool.md` with YAML frontmatter
2. Optionally create execution script in `execution/my_tool.py`
3. The dispatcher will auto-discover it

## Troubleshooting

### "Ollama not responding"

Make sure Ollama is running:
```bash
ollama serve
```

### "Voice transcription not available"

Install faster-whisper:
```bash
pip install faster-whisper
```

And ensure FFmpeg is installed.

### "Tool not found"

Run `/refresh` to re-scan tools, or check that your directive has valid YAML frontmatter.
