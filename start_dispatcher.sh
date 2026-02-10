#!/bin/bash
# Start the Personal Assistant Dispatcher
# This script runs the dispatcher with proper paths

set -e

echo "========================================"
echo "Starting Personal Assistant Dispatcher"
echo "========================================"
echo

# Get script directory
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR/dispatcher"

# Check if Ollama is running
echo "[CHECK] Verifying Ollama is running..."
if ! curl -s http://localhost:11434/api/tags > /dev/null 2>&1; then
    echo "[ERROR] Ollama is not running!"
    echo
    echo "Please start Ollama first:"
    echo "  1. Open Ollama application"
    echo "  2. Wait for it to start"
    echo "  3. Run this script again"
    echo
    exit 1
fi
echo "[OK] Ollama is running"
echo

# Check if token.json exists
if [ ! -f "../token.json" ]; then
    echo "[WARNING] Google Calendar token.json not found"
    echo
    echo "To enable calendar features, run:"
    echo "  python ../execution/authenticate_google_calendar.py"
    echo
    echo "Continuing without calendar..."
    echo
fi

# Start the dispatcher
echo "[START] Starting dispatcher..."
echo
python main.py

echo
echo "========================================"
echo "Dispatcher stopped"
echo "========================================"
