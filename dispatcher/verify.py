"""
Verification Script

Run this to check if all dispatcher components are working.

Usage:
    python -m dispatcher.verify
"""

import asyncio
import sys
from pathlib import Path


def check_imports():
    """Check all imports work."""
    print("Checking imports...")
    errors = []

    try:
        from dispatcher.config import get_config, Config
        print("  [OK] config")
    except Exception as e:
        errors.append(f"  [FAIL] config: {e}")

    try:
        from dispatcher.llm.ollama import OllamaClient
        print("  [OK] llm.ollama")
    except Exception as e:
        errors.append(f"  [FAIL] llm.ollama: {e}")

    try:
        from dispatcher.llm.qwen import QwenToolCaller
        print("  [OK] llm.qwen")
    except Exception as e:
        errors.append(f"  [FAIL] llm.qwen: {e}")

    try:
        from dispatcher.discovery.unified import ToolRegistry
        print("  [OK] discovery.unified")
    except Exception as e:
        errors.append(f"  [FAIL] discovery.unified: {e}")

    try:
        from dispatcher.obsidian.vault import VaultManager
        from dispatcher.obsidian.memory import ConversationMemory
        from dispatcher.obsidian.search import VaultSearch
        print("  [OK] obsidian (vault, memory, search)")
    except Exception as e:
        errors.append(f"  [FAIL] obsidian: {e}")

    try:
        from dispatcher.core.orchestrator import Orchestrator
        print("  [OK] core.orchestrator")
    except Exception as e:
        errors.append(f"  [FAIL] core.orchestrator: {e}")

    try:
        from dispatcher.telegram.handler import TelegramHandler
        print("  [OK] telegram.handler")
    except Exception as e:
        errors.append(f"  [FAIL] telegram.handler: {e}")

    # Optional: voice
    try:
        from dispatcher.voice.transcribe import VoiceTranscriber
        print("  [OK] voice.transcribe")
    except ImportError:
        print("  [WARN] voice.transcribe: faster-whisper not installed")
    except Exception as e:
        errors.append(f"  [FAIL] voice.transcribe: {e}")

    return errors


def check_config():
    """Check configuration loads."""
    print("\nChecking configuration...")
    try:
        from dispatcher.config import get_config
        config = get_config()
        print(f"  [OK] Telegram bot token: ...{config.telegram.bot_token[-8:]}")
        print(f"  [OK] Telegram user ID: {config.telegram.user_id}")
        print(f"  [OK] Ollama URL: {config.ollama.base_url}")
        print(f"  [OK] Ollama model: {config.ollama.model}")
        print(f"  [OK] Vault path: {config.vault.path}")
        return []
    except Exception as e:
        return [f"  [FAIL] Config error: {e}"]


def check_tool_discovery():
    """Check tool discovery works."""
    print("\nChecking tool discovery...")
    try:
        from dispatcher.config import get_config
        from dispatcher.discovery.unified import ToolRegistry

        config = get_config()
        registry = ToolRegistry(
            skills_path=config.skills_path,
            directives_path=config.directives_path
        )

        tools = registry.discover()
        skills = sum(1 for t in tools.values() if t.source_type == "skill")
        directives = sum(1 for t in tools.values() if t.source_type == "directive")

        print(f"  [OK] Discovered {len(tools)} tools:")
        print(f"       - {skills} skills from .claude/skills/")
        print(f"       - {directives} directives from directives/")

        if tools:
            print("\n  Sample tools:")
            for i, (tid, tool) in enumerate(list(tools.items())[:5]):
                paid = "(paid)" if tool.requires_confirmation else ""
                print(f"    - {tool.name} {paid}")

        return []
    except Exception as e:
        return [f"  [FAIL] Discovery error: {e}"]


def check_vault():
    """Check Obsidian vault."""
    print("\nChecking Obsidian vault...")
    try:
        from dispatcher.config import get_config
        from dispatcher.obsidian.vault import VaultManager

        config = get_config()
        vault = VaultManager(config.vault.path)

        if not config.vault.path.exists():
            print(f"  [INFO] Vault not found, creating at: {config.vault.path}")
            vault.ensure_structure()
            print("  [OK] Vault structure created")
        else:
            print(f"  [OK] Vault exists at: {config.vault.path}")

        # Check folders
        for folder in ["Daily", "Conversations", "Learnings", "Entities"]:
            folder_path = config.vault.path / folder
            notes = vault.list_notes(folder) if folder_path.exists() else []
            print(f"       - {folder}: {len(notes)} notes")

        return []
    except Exception as e:
        return [f"  [FAIL] Vault error: {e}"]


async def check_ollama():
    """Check Ollama connection."""
    print("\nChecking Ollama connection...")
    try:
        from dispatcher.config import get_config
        from dispatcher.llm.ollama import OllamaClient

        config = get_config()
        client = OllamaClient(
            base_url=config.ollama.base_url,
            model=config.ollama.model
        )

        is_healthy = await client.check_health()

        if is_healthy:
            models = await client.list_models()
            print(f"  [OK] Ollama is running at {config.ollama.base_url}")
            print(f"  [OK] Available models: {', '.join(models[:5])}")

            if config.ollama.model in models:
                print(f"  [OK] Configured model '{config.ollama.model}' is available")
            else:
                print(f"  [WARN] Configured model '{config.ollama.model}' not found")
                print(f"         Run: ollama pull {config.ollama.model}")
            return []
        else:
            return [f"  [FAIL] Ollama not responding at {config.ollama.base_url}"]

    except Exception as e:
        return [f"  [FAIL] Ollama error: {e}"]


def main():
    """Run all checks."""
    print("=" * 50)
    print("Dispatcher Verification")
    print("=" * 50)

    all_errors = []

    # Run checks
    all_errors.extend(check_imports())
    all_errors.extend(check_config())
    all_errors.extend(check_tool_discovery())
    all_errors.extend(check_vault())

    # Async checks
    all_errors.extend(asyncio.run(check_ollama()))

    # Summary
    print("\n" + "=" * 50)
    if all_errors:
        print("VERIFICATION FAILED")
        print("Errors found:")
        for err in all_errors:
            print(err)
        sys.exit(1)
    else:
        print("VERIFICATION PASSED")
        print("\nYou can now run the dispatcher:")
        print("  python -m dispatcher.main")
        sys.exit(0)


if __name__ == "__main__":
    main()
