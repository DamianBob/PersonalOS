# How to Start the Dispatcher

## Quick Start

### Windows
Double-click: `start_dispatcher.bat`

Or from command line:
```bash
cd "D:\vs code projects folder\PersonalOS"
python run_dispatcher.py
```

### Linux/Mac
```bash
cd /path/to/PersonalOS
./start_dispatcher.sh
```

Or:
```bash
python run_dispatcher.py
```

## Prerequisites

### 1. Ollama Must Be Running
The dispatcher requires Ollama to be running with the Qwen model.

**Check if Ollama is running:**
```bash
curl http://localhost:11434/api/tags
```

**If not running:**
- Windows: Open Ollama application from Start menu
- Mac: Open Ollama from Applications
- Linux: `ollama serve`

**Verify Qwen model is installed:**
```bash
ollama list
```

Should show: `qwen3:30b-a3b-q4_K_M` (or your configured model)

**If not installed:**
```bash
ollama pull qwen3:30b-a3b-q4_K_M
```

### 2. Google Calendar (Optional)
If you haven't authenticated Google Calendar yet:

```bash
python execution/authenticate_google_calendar.py
```

This will:
- Open your browser for Google OAuth
- Generate `token.json`
- Test the calendar connection

**Skip this if you don't need calendar features** - the dispatcher will work without it.

### 3. Environment Variables
The dispatcher needs `.env` file with:
```
TELEGRAM_BOT_TOKEN=your_token_here
TELEGRAM_USER_ID=your_user_id_here
```

If missing, the dispatcher will show an error.

## What Happens When You Start

1. **Pre-flight checks:**
   - ✓ Ollama connectivity
   - ✓ Google Calendar token (warning if missing)
   - ✓ Environment variables

2. **Initialization:**
   - Loads configuration
   - Initializes Obsidian vault
   - Connects to Telegram
   - Starts RAG indexing (background)
   - Starts reminder scheduler

3. **Health check:**
   ```
   Ollama: OK
   Embeddings: OK (nomic-embed-text)
   Tools: 15 total (11 internal)
   Vault: OK
   RAG: 250 chunks indexed
   Scheduler: 3 reminders pending
   Calendar: OK
   ```

4. **Ready:**
   ```
   Dispatcher started. Waiting for messages...
   ```

Now you can send messages via Telegram!

## Troubleshooting

### "Error: Ollama is not running"
**Fix:**
1. Start Ollama application
2. Wait ~5 seconds for it to initialize
3. Try starting dispatcher again

### "ModuleNotFoundError: No module named 'dispatcher'"
**Fix:**
Don't run as a module. Use the startup scripts instead:
```bash
# ❌ Wrong
python -m dispatcher.main

# ✅ Right
python run_dispatcher.py
```

### "TELEGRAM_BOT_TOKEN environment variable is required"
**Fix:**
Create/update `.env` file in project root:
```
TELEGRAM_BOT_TOKEN=your_token_here
TELEGRAM_USER_ID=your_user_id_here
```

### "Calendar: NOT CONFIGURED"
**Fix:**
Run authentication script:
```bash
python execution/authenticate_google_calendar.py
```

This is optional - dispatcher works without calendar.

### "Embeddings: NOT FOUND (nomic-embed-text)"
**Fix:**
Pull the embedding model:
```bash
ollama pull nomic-embed-text
```

RAG search won't work without this, but basic functionality will.

### Port Already in Use
If you get "Address already in use" error:

**Check if dispatcher is already running:**
```bash
# Windows
tasklist | findstr python

# Linux/Mac
ps aux | grep dispatcher
```

Kill the existing process and try again.

## Stopping the Dispatcher

**Gracefully:**
- Press `Ctrl+C` in the terminal
- Dispatcher will shut down cleanly

**Force stop:**
- Windows: Close terminal window
- Linux/Mac: `killall python` (kills all Python processes - use carefully)

## Running in Background

### Linux/Mac
```bash
nohup python run_dispatcher.py > dispatcher.log 2>&1 &
```

Check logs:
```bash
tail -f dispatcher.log
```

### Windows
Use Windows Task Scheduler:
1. Create new task
2. Trigger: At startup
3. Action: Start program
4. Program: `python.exe`
5. Arguments: `run_dispatcher.py`
6. Start in: `D:\vs code projects folder\PersonalOS`

## Logs

Logs are displayed in the terminal. To save logs:

```bash
python run_dispatcher.py 2>&1 | tee dispatcher.log
```

## Next Steps

After the dispatcher is running:

1. **Test it** - Send a message to your Telegram bot
2. **Try calendar** - Ask "do i have anything scheduled today?"
3. **Set reminders** - "remind me at 3pm to call John"
4. **Store notes** - "remember that John's email is john@example.com"

## Getting Help

If you're stuck:
1. Check logs for errors
2. Run health check: Send "status" to bot
3. Check this README's troubleshooting section
4. Verify prerequisites are met

## Files

- `run_dispatcher.py` - Python launcher (recommended)
- `start_dispatcher.bat` - Windows batch script
- `start_dispatcher.sh` - Linux/Mac shell script
- `dispatcher/main.py` - Actual dispatcher entry point
