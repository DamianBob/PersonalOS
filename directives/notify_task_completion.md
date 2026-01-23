---
description: Play notification sound when tasks complete
triggers: ["task finished", "notify user", "alert completion", "sound notification"]
inputs: Optional sound name (defaults to "Glass")
outputs: Audible notification sound played on macOS
---

# Notify Task Completion

## Purpose
Play a notification sound to alert the user when a task completes. Used when the user is likely working in another application and needs an audible alert.

## When to Use
- **Automatically**: After completing any multi-step task (3+ steps)
- **Automatically**: After long-running operations (>30 seconds)
- **User preference**: If the user mentions they alt-tab or multitask
- **Explicitly**: When user requests notifications

## Tool
`execution/notify_complete.py`

## Usage

### Basic (default "Glass" sound)
```bash
python3 execution/notify_complete.py
```

### Custom sound
```bash
python3 execution/notify_complete.py Hero
python3 execution/notify_complete.py Ping
python3 execution/notify_complete.py Submarine
```

### Available sounds
- **Glass** (default) - Clean, pleasant chime
- **Hero** - Triumphant fanfare
- **Ping** - Quick notification ping
- **Funk** - Fun, upbeat tone
- **Submarine** - Sonar-style beep
- **Sosumi** - Classic Mac sound
- **Tink** - Gentle tap
- **Basso** - Low alert tone

Full list: `/System/Library/Sounds/`

## Integration with Workflow

### In Orchestration Layer
After completing a task, call the notification:

```python
# Task completed successfully
subprocess.run(["python3", "execution/notify_complete.py", "Hero"])
```

Or via bash:
```bash
python3 execution/notify_complete.py && echo "Task complete!"
```

### Notification Strategy
1. **Single-step tasks**: No notification (user is likely watching)
2. **Multi-step tasks**: Notify on completion
3. **Long operations**: Notify on completion (scraping, enrichment, etc.)
4. **Errors**: Consider a different sound (e.g., "Basso" for failures)

## Error Handling
- If specified sound doesn't exist, falls back to "Glass"
- If `afplay` unavailable, script exits with error
- Non-blocking: won't interrupt workflow if sound fails

## Platform Support
- **macOS**: Full support via `afplay`
- **Linux**: Would need adaptation (e.g., `paplay`, `aplay`)
- **Windows**: Would need adaptation (e.g., `winsound` module)

## Edge Cases
- **Sound disabled**: User may have system muted
- **Remote session**: Sound may not play over SSH
- **Background process**: Works fine from terminal sessions

## Future Enhancements
- System notifications (banner alerts) via `osascript`
- Different sounds for success vs. failure
- Volume control
- Cross-platform support

---

## Changelog

### 2026-01-14
- Initial creation
- Basic macOS notification via afplay
- Support for custom sound selection
