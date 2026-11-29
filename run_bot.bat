@echo off
title GATE Study Bot - Scheduler
echo ========================================
echo GATE Study Telegram Bot
echo ========================================
echo.

cd /d "%~dp0"

echo Activating virtual environment...
call venv\Scripts\activate.bat

echo Starting scheduler...
echo Press Ctrl+C to stop
echo.

python scheduler.py

pause