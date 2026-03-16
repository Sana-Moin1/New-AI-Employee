@echo off
REM AI Employee - Bronze Tier Startup Script
REM This script starts both the Filesystem Watcher and Orchestrator

echo ============================================
echo   AI Employee - Bronze Tier Startup
echo ============================================
echo.

REM Check if Python is available
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not on PATH
    echo Please install Python 3.10+ and try again.
    pause
    exit /b 1
)

REM Check if dependencies are installed
python -c "import watchdog" >nul 2>&1
if errorlevel 1 (
    echo Installing dependencies...
    pip install -r requirements.txt
    if errorlevel 1 (
        echo ERROR: Failed to install dependencies
        pause
        exit /b 1
    )
)

echo Starting Filesystem Watcher and Orchestrator...
echo.
echo Watcher: Monitoring AI_Employee_Vault/Drop/ for new files
echo Orchestrator: Processing items in Needs_Action/
echo.
echo Press Ctrl+C in each window to stop that component.
echo.
pause

REM Start Filesystem Watcher in new window
start "AI Employee - Filesystem Watcher" python scripts\filesystem_watcher.py

REM Wait a moment for watcher to initialize
timeout /t 2 /nobreak >nul

REM Start Orchestrator in new window
start "AI Employee - Orchestrator" python scripts\orchestrator.py

echo.
echo Both components started!
echo.
echo To stop:
echo   1. Close the Orchestrator window first
echo   2. Close the Filesystem Watcher window
echo.
echo To test: Drop a file into AI_Employee_Vault\Drop\ folder
