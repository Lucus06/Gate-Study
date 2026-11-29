# GATE Study Telegram Bot 🤖

A Python-based Telegram bot that sends daily GATE exam preparation questions, flashcards, and study topics.

## Features

- 📱 **Telegram Integration**: Receive daily study material directly in Telegram
- 📝 **Multiple Study Modes**: MCQ questions, flashcards, and syllabus topics
- 🎯 **Subject Selection**: Choose from GATE subjects (CS, EE, ME, CE, EC, IN)
- ⏰ **Scheduled Delivery**: Daily messages at your preferred time
- 💡 **Explanations**: All questions come with detailed explanations
- 🔄 **Cycle Through Questions**: No repeats in a single day
- 📊 **Progress Tracking**: Monitor your study progress

## Prerequisites

1. **Python 3.8+** installed on your system
2. **Telegram Bot Token** (get from @BotFather)
3. **Your Telegram User ID** (get from @userinfobot)

## Quick Setup

### Option 1: Simple Setup Script

1. Double-click `setup_bot.bat` and follow the prompts
2. Edit the `.env` file with your credentials:
   - `BOT_TOKEN`: Your bot token from @BotFather
   - `USER_ID`: Your Telegram user ID
   - `GATE_SUBJECT`: Set your GATE subject (default: CS)
   - `STUDY_MODE`: Choose from mcq/flashcard/syllabus (default: mcq)
   - `DAILY_TIME`: Set message time (default: 09:00)

3. Double-click `run_bot.bat` to start the scheduler

### Option 2: Manual Setup

```bash
cd D:\GATE BOTT
python -m venv venv
.\venv\Scripts\python.exe -m pip install python-telegram-bot python-dotenv schedule
```

3. Copy `.env.example` to `.env` and fill in your details
4. Run: `.\venv\Scripts\python.exe scheduler.py`

## Configuration

Edit `.env` file with your preferences:

| Variable | Description | Default |
|----------|-------------|---------|
| `BOT_TOKEN` | Telegram bot token | (required) |
| `USER_ID` | Your Telegram user ID | (required) |
| `GATE_SUBJECT` | Subject code (CS, EE, ME, CE, EC, IN) | CS |
| `STUDY_MODE` | Study mode (mcq, flashcard, syllabus) | mcq |
| `DAILY_TIME` | Delivery time (HH:MM 24h format) | 09:00 |

## Getting Your Credentials

### Step 1: Create a Bot Token
1. Open Telegram and search for **@BotFather**
2. Send `/newbot` command
3. Follow the prompts to create your bot
4. Copy the token API key
5. Save it in `.env` file as `BOT_TOKEN=your_token_here`

### Step 2: Get Your User ID
1. Open Telegram and search for **@userinfobot**
2. Send `/start`
3. Copy your **User ID**
4. Save it in `.env` file as `USER_ID=your_user_id_here`

## Study Modes

### MCQ Mode (Default)
Multiple choice questions with options and explanations.

```
Q: What is the time complexity of binary search?
A) O(n)
B) O(n log n)
C) O(log n)  ← Correct
D) O(n^2)

Explanation: Binary search halves the search space each iteration.
```

### Flashcard Mode
Question-answer pairs for memorization.

```
Q: What is the height of a complete binary tree with n nodes?
A: ⌊log₂(n+1)⌋ - 1
```

### Syllabus Mode
Daily topic suggestions from GATE syllabus.

## Project Structure

```
GATE BOTT/
├── bot.py                 # Main bot with interactive commands
├── scheduler.py           # Background scheduler for daily messages
├── requirements.txt       # Python dependencies
├── setup_bot.bat          # Automated setup script
├── run_bot.bat            # Scheduler runner
├── README.md              # This file
├── .env.example           # Environment template
├── .env                   # Your configuration (created during setup)
├── data/
│   ├── study_questions.json  # MCQ questions by subject
│   ├── flashcards.json       # Flashcards by subject
│   └── syllabus.md           # GATE syllabus content
└── venv/                   # Python virtual environment
```

## Available Commands

Once the bot is running, you can use these commands:

| Command | Description |
|---------|-------------|
| `/start` | Show welcome message and current settings |
| `/help` | Show available commands and study modes |
| `/daily` | Get today's study material immediately |
| `/progress` | View study progress and statistics |
| `/stats` | Show total questions available |

## Adding More Content

### Adding Questions

Edit `data/study_questions.json`:

```json
{
  "CS": {
    "Algorithms": [
      {
        "question": "Your question here?",
        "options": ["A) Option 1", "B) Option 2", "C) Option 3", "D) Option 4"],
        "answer": "A",
        "explanation": "Explanation here"
      }
    ]
  }
}
```

### Adding Flashcards

Edit `data/flashcards.json`:

```json
{
  "CS": {
    "Important Concepts": [
      {
        "front": "What is this?",
        "back": "The answer is here"
      }
    ]
  }
}
```

### Adding New Subjects

1. Add subject code to `SUBJECTS` list in both `bot.py` and `scheduler.py`
2. Add questions/flashcards for the new subject

## Running as a Background Service

### Method 1: Windows Task Scheduler

1. Open Task Scheduler
2. Create Basic Task
3. Set trigger to "At startup" or your preferred schedule
4. Action: "Start a program"
5. Program: `D:\GATE BOTT\run_bot.bat`

### Method 2: Using NSSM (Non-Sucking Service Manager)

```cmd
nssm install GATEStudyBot "D:\GATE BOTT\run_bot.bat"
nssm start GATEStudyBot
```

## Troubleshooting

### Bot not responding
- Check if `BOT_TOKEN` is correct in `.env`
- Ensure the bot is started by @BotFather
- Check console for error messages

### No daily messages
- Verify `USER_ID` is correct in `.env`
- Check time format (24-hour format)
- Ensure Windows task/run isn't timing out

### Import errors
- Run the setup script again
- Make sure dependencies are installed

## Timeline for GATE Exam

The bot is configured with **February first week** as your target. 

### Recommended Study Plan:

| Topic | Days |
|-------|------|
| Engineering Math | 10 days |
| Digital Logic | 5 days |
| Computer Org | 7 days |
| Data Structures | 10 days |
| Algorithms | 10 days |
| OS | 7 days |
| Databases | 5 days |
| Networks | 7 days |
| Theory of Comp | 7 days |
| Practice Tests | 15 days |

**Total: ~83 days** (from now until February)

Daily: 1 subject + 1 MCQ + 1 flashcard

## License

This project is for educational purposes. GATE is a registered trademark of IISc Bangalore.

## Contributing

Feel free to add more questions, subjects, or features!