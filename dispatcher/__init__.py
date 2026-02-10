"""
Personal Assistant Dispatcher

A local, always-on personal assistant that:
- Runs Qwen3-Coder via Ollama (no cloud LLM dependency)
- Uses Telegram as the interface (text + voice notes)
- Transcribes voice with faster-whisper (local Whisper)
- Stores memory and knowledge in an Obsidian vault
- Auto-discovers skills/directives from the existing DOE architecture
"""

__version__ = "0.1.0"
