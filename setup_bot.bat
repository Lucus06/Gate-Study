@echo off
title GATE Study Bot - Setup
echo ========================================
echo GATE Study Bot Setup
echo ========================================
echo.

cd /d "%~dp0"

echo 1. Creating .env file...
if not exist .env (
    copy .env.example .env
    echo Created .env file
    echo.
    echo Please edit the .env file with your credentials:
    echo   - BOT_TOKEN: Get from @BotFather on Telegram
    echo   - USER_ID: Get from @userinfobot on Telegram
    echo   - GATE_SUBJECT: CS, EE, ME, CE, EC, or IN
    echo   - STUDY_MODE: mcq, flashcard, or syllabus
    echo   - DAILY_TIME: HH:MM format (24-hour)
    echo.
) else (
    echo .env file already exists
    echo.
)

echo 2. Checking virtual environment...
if not exist venv (
    echo Creating virtual environment...
    python -m venv venv
) else (
    echo Virtual environment already exists
)

echo.
echo 3. Installing dependencies...
call venv\Scripts\python.exe -m pip install python-telegram-bot python-dotenv schedule

echo.
echo Setup complete!
echo.
echo Next steps:
echo 1. Edit .env file with your Telegram bot token and user ID
echo 2. Run run_bot.bat to start the scheduler
echo.
echo To get USER_ID:
echo   - Start Telegram app
echo   - Search for @userinfobot
echo   - Send /start and copy your ID
echo.
pause