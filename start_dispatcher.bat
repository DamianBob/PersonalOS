@echo off
REM Start the Personal Assistant Dispatcher
REM This script runs the dispatcher with proper paths

echo ========================================
echo Starting Personal Assistant Dispatcher
echo ========================================
echo.

REM Change to dispatcher directory
cd /d "%~dp0dispatcher"

REM Check if Ollama is running
echo [CHECK] Verifying Ollama is running...
curl -s http://localhost:11434/api/tags >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Ollama is not running!
    echo.
    echo Please start Ollama first:
    echo   1. Open Ollama application
    echo   2. Wait for it to start
    echo   3. Run this script again
    echo.
    pause
    exit /b 1
)
echo [OK] Ollama is running
echo.

REM Check if token.json exists
if not exist "..\token.json" (
    echo [WARNING] Google Calendar token.json not found
    echo.
    echo To enable calendar features, run:
    echo   python ..\execution\authenticate_google_calendar.py
    echo.
    echo Continuing without calendar...
    echo.
)

REM Start the dispatcher
echo [START] Starting dispatcher...
echo.
python main.py

REM If dispatcher exits, show message
echo.
echo ========================================
echo Dispatcher stopped
echo ========================================
pause
