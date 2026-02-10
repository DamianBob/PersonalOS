#!/usr/bin/env python3
"""
Dispatcher Launcher

Runs the dispatcher from the project root directory.
Handles path setup and pre-flight checks.
"""

import sys
import os
from pathlib import Path

# Get project root and add to path
project_root = Path(__file__).parent.resolve()
sys.path.insert(0, str(project_root))

def check_ollama():
    """Check if Ollama is running."""
    import urllib.request
    try:
        urllib.request.urlopen("http://localhost:11434/api/tags", timeout=2)
        return True
    except Exception:
        return False

def check_token():
    """Check if Google Calendar token exists."""
    return (project_root / "token.json").exists()

def main():
    """Run pre-flight checks and start dispatcher."""
    print("=" * 60)
    print("Personal Assistant Dispatcher")
    print("=" * 60)
    print()

    # Check Ollama
    print("[CHECK] Verifying Ollama is running...")
    if not check_ollama():
        print("[ERROR] Ollama is not running!")
        print()
        print("Please start Ollama first:")
        print("  1. Open Ollama application")
        print("  2. Wait for it to start")
        print("  3. Run this script again")
        print()
        sys.exit(1)
    print("[OK] Ollama is running")
    print()

    # Check token
    if not check_token():
        print("[WARNING] Google Calendar token.json not found")
        print()
        print("To enable calendar features, run:")
        print("  python execution/authenticate_google_calendar.py")
        print()
        print("Continuing without calendar...")
        print()

    # Start dispatcher
    print("[START] Starting dispatcher...")
    print()
    print("=" * 60)
    print()

    # Import and run dispatcher main
    from dispatcher.main import run
    run()

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n[STOPPED] Dispatcher interrupted by user")
        sys.exit(0)
    except Exception as e:
        print(f"\n[ERROR] {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
