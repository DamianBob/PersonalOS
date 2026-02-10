# Dispatcher Quick Start

## Start the Dispatcher

```bash
cd "D:\vs code projects folder\PersonalOS"
python run_dispatcher.py
```

You should see:
```
============================================================
Personal Assistant Dispatcher
============================================================

[CHECK] Verifying Ollama is running...
[OK] Ollama is running

[START] Starting dispatcher...

============================================================

Health check:
Ollama: OK
Embeddings: OK (nomic-embed-text)
Tools: 47 total (17 internal)
Vault: OK
RAG: 676 chunks indexed
Scheduler: 0 reminders pending
Calendar: OK

Dispatcher started. Waiting for messages...
```

## Test It Works

Send a message to your Telegram bot. Try:
- "do i have anything scheduled for today?" ✅
- "do i have anything scheduler for today?" ✅ (typo works!)
- "remind me at 3pm to call John"
- "what's on my calendar?"

All queries should work correctly now, even with typos!

## If It Fails

### Error: "Ollama is not running"
1. Start Ollama application
2. Wait 5 seconds
3. Try again

### Error: "ModuleNotFoundError"
Make sure you're running from project root:
```bash
cd "D:\vs code projects folder\PersonalOS"
python run_dispatcher.py
```

NOT:
```bash
cd dispatcher
python main.py  # ❌ This won't work
```

## Stop the Dispatcher

Press `Ctrl+C` in the terminal

## Fuzzy Matching is Now Enabled!

The dispatcher now handles:
- ✅ Typos: "scheduler" vs "scheduled"
- ✅ Variations: "schedule" vs "scheduled"
- ✅ Different phrasings

Test it:
- "do i have anything **scheduler** for today?" (typo)
- "whats on my **calander**" (typo)
- "any **meetins** today" (typo)

All will work correctly!

## Files

- **`run_dispatcher.py`** - Main launcher (use this!)
- **`start_dispatcher.bat`** - Windows batch script
- **`start_dispatcher.sh`** - Linux/Mac shell script

## Next Steps

1. Start dispatcher: `python run_dispatcher.py`
2. Test via Telegram
3. Enjoy fuzzy matching - typos are handled automatically!

---

**Health Check Output Explained:**
- **Ollama: OK** - LLM backend is running
- **Embeddings: OK** - Semantic search model loaded
- **Tools: 47 total (17 internal)** - Available tools for the assistant
- **Vault: OK** - Obsidian note storage working
- **RAG: 676 chunks indexed** - Semantic search database ready
- **Scheduler: 0 reminders pending** - Reminder system active
- **Calendar: OK** - Google Calendar connected (with fuzzy matching!)
