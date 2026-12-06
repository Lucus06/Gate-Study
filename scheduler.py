import asyncio
import json
import logging
import os
import random
import time
from datetime import datetime
from pathlib import Path

import schedule
from dotenv import load_dotenv
from telegram import Bot

# Load environment variables
load_dotenv()

# Configuration
BOT_TOKEN = os.getenv("BOT_TOKEN")
USER_ID = os.getenv("USER_ID")
DAILY_TIME = os.getenv("DAILY_TIME", "09:00")
GATE_SUBJECT = os.getenv("GATE_SUBJECT", "CS")
STUDY_MODE = os.getenv("STUDY_MODE", "mcq")

# Setup logging
logging.basicConfig(
    format="%(asctime)s - %(levelname)s - %(message)s",
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Data paths
DATA_DIR = Path(__file__).parent / "data"
SUBJECTS = ["CS", "EE", "ME", "CE", "EC", "IN"]
STUDY_MODES = ["mcq", "flashcard", "syllabus"]

# Track answered questions to cycle through them
answered_questions = set()


def load_questions():
    """Load study questions from JSON file."""
    questions_file = DATA_DIR / "study_questions.json"
    if questions_file.exists():
        with open(questions_file, "r") as f:
            return json.load(f)
    return {subj: {} for subj in SUBJECTS}


def load_flashcards():
    """Load flashcards from JSON file."""
    flashcards_file = DATA_DIR / "flashcards.json"
    if flashcards_file.exists():
        with open(flashcards_file, "r") as f:
            return json.load(f)
    return {subj: {} for subj in SUBJECTS}


def load_syllabus():
    """Load syllabus content from markdown file."""
    syllabus_file = DATA_DIR / "syllabus.md"
    if syllabus_file.exists():
        with open(syllabus_file, "r") as f:
            return f.read()
    return ""


# Global data loaded at startup
QUESTIONS = load_questions()
FLASHCARDS = load_flashcards()
SYLLABUS = load_syllabus()


async def send_daily_message():
    """Send daily study message."""
    try:
        if not BOT_TOKEN or not USER_ID:
            logger.error("Bot token or user ID not configured")
            return

        bot = Bot(token=BOT_TOKEN)

        subject_data = QUESTIONS.get(GATE_SUBJECT, {})
        flashcards_data = FLASHCARDS.get(GATE_SUBJECT, {})

        current_time = datetime.now().strftime("%H:%M")

        if STUDY_MODE == "mcq":
            # Send MCQ question
            topics = list(subject_data.keys())
            if topics:
                topic = random.choice(topics)
                questions = subject_data[topic]
                if questions:
                    q = random.choice(questions)
                    msg = f"""🌅 Good morning! Here's your daily GATE question:

📝 **Q:** {q['question']}

{chr(10).join(q['options'])}

💡 Explanation: {q['explanation']}

Reply with the answer or type /daily for more!
"""
                    await bot.send_message(chat_id=int(USER_ID), text=msg, parse_mode="Markdown")
                    logger.info(f"Sent MCQ question for {GATE_SUBJECT} at {current_time}")

        elif STUDY_MODE == "flashcard":
            # Send flashcard
            topics = list(flashcards_data.keys())
            if topics:
                topic = random.choice(topics)
                cards = flashcards_data[topic]
                if cards:
                    card = random.choice(cards)
                    msg = f"""🃏 Flashcard for Today:

**Question:** {card['front']}

**Answer:** {card['back']}

Keep practicing daily! Type /daily for more!
"""
                    await bot.send_message(chat_id=int(USER_ID), text=msg, parse_mode="Markdown")
                    logger.info(f"Sent flashcard for {GATE_SUBJECT} at {current_time}")

        else:
            # Send syllabus topic
            topics = {
                "CS": [
                    "Engineering Mathematics",
                    "Digital Logic",
                    "Computer Organization",
                    "Programming and Data Structures",
                    "Algorithms",
                    "Operating System",
                    "Computer Networks",
                    "Information Security"
                ],
                "EE": [
                    "Electrical Machines",
                    "Power Systems",
                    "Power Electronics",
                    "Control Systems",
                    "Signals and Systems",
                    "Analog Electronics"
                ],
                "ME": [
                    "Thermodynamics",
                    "Fluid Mechanics",
                    "Heat Transfer",
                    "Strength of Materials",
                    "Machine Design",
                    "Theory of Machines"
                ]
            }

            subject_topics = topics.get(GATE_SUBJECT, topics["CS"])
            current_topic = random.choice(subject_topics)

            msg = f"""📚 Today's Syllabus Topic:

**Subject:** {GATE_SUBJECT}
**Focus Topic:** {current_topic}

Study this section thoroughly!

You can type /daily to get more topics.
"""
            await bot.send_message(chat_id=int(USER_ID), text=msg, parse_mode="Markdown")
            logger.info(f"Sent syllabus topic for {GATE_SUBJECT} at {current_time}")

    except Exception as e:
        logger.error(f"Error sending daily message: {e}")


def run_scheduler():
    """Wrapper to run the async send_daily_message in the synchronous schedule loop."""
    asyncio.run(send_daily_message())


async def main():
    """Main entry point for the scheduler."""
    global DAILY_TIME, GATE_SUBJECT, STUDY_MODE

    if not BOT_TOKEN:
        logger.error("BOT_TOKEN not found in .env file")
        return

    if not USER_ID:
        logger.error("USER_ID not found in .env file - you won't receive messages")
        return

    # Simple check for numeric ID
    try:
        int(USER_ID)
    except ValueError:
        logger.error(f"USER_ID '{USER_ID}' is invalid. It MUST be a numerical ID. Find it using @userinfobot")
        return

    logger.info(f"Starting GATE Study Bot Scheduler")
    logger.info(f"Subject: {GATE_SUBJECT}, Mode: {STUDY_MODE}, Time: {DAILY_TIME}")

    # Test message
    try:
        bot = Bot(token=BOT_TOKEN)
        await bot.send_message(
            chat_id=int(USER_ID),
            text=f"✅ GATE Study Bot is now active!\n\n📧 Daily messages will arrive at {DAILY_TIME}\n📚 Subject: {GATE_SUBJECT}\n🎯 Mode: {STUDY_MODE}"
        )
        logger.info("Test message sent successfully!")
    except Exception as e:
        logger.error(f"Failed to send test message: {e}")

    # Schedule daily message
    schedule.every().day.at(DAILY_TIME).do(run_scheduler)

    logger.info(f"Scheduled daily message for {DAILY_TIME}")

    # Keep running
    while True:
        schedule.run_pending()
        await asyncio.sleep(60)  # Check every minute


if __name__ == "__main__":
    asyncio.run(main())
