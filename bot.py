#!/usr/bin/env python3
"""
GATE Study Telegram Bot
Sends daily study questions to help prepare for GATE exam.
"""

import json
import logging
import os
import random
from datetime import datetime
from pathlib import Path

import schedule
from dotenv import load_dotenv
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder,
    CallbackContext,
    CommandHandler,
    ContextTypes,
)

# Load environment variables
load_dotenv()

# Configuration
BOT_TOKEN = os.getenv("BOT_TOKEN")
USER_ID_STR = os.getenv("USER_ID", "")
USER_ID = int(USER_ID_STR) if USER_ID_STR else 0
STUDY_MODE = os.getenv("STUDY_MODE", "mcq")  # mcq, flashcard, syllabus
DAILY_TIME = os.getenv("DAILY_TIME", "09:00")
GATE_SUBJECT = os.getenv("GATE_SUBJECT", "CS")

# Setup logging
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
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


async def start(update: Update, context: CallbackContext) -> None:
    """Send a welcome message when the command /start is issued."""
    user = update.effective_user
    welcome_text = f"""
🤖 Welcome to GATE Study Bot!

Hello {user.first_name}! I'm your daily study companion for GATE exam preparation.

📊 Current Configuration:
• Subject: {GATE_SUBJECT}
• Study Mode: {STUDY_MODE}
• Daily Time: {DAILY_TIME}

Commands:
• /start - Show this welcome message
• /help - Show available commands
• /daily - Get today's study material now
• /change_subject - Change GATE subject (CS, EE, ME, CE, EC, IN)
• /change_mode - Change study mode (mcq, flashcard, syllabus)
• /set_time - Set daily reminder time
• /progress - Show your study progress
• /materials - List PDF notes and PYQs
• /get_file <name> - Download a specific file

I'll send you daily questions to help you study efficiently!
📅 Next message: {DAILY_TIME} IST
"""
    await update.message.reply_text(welcome_text)


async def help_command(update: Update, context: CallbackContext) -> None:
    """Show help message."""
    help_text = """
❓ Help - GATE Study Bot

Available Commands:
• /start - Welcome message and current settings
• /daily - Get today's study item immediately
• /change_subject <CS|EE|ME|CE|EC|IN> - Switch subjects
• /change_mode <mcq|flashcard|syllabus> - Switch study mode
• /set_time <HH:MM> - Set daily reminder time (24h format)
• /progress - View study statistics
• /stats - Show questions count per topic

Study Modes:
• MCQ - Multiple choice questions with explanations
• flashcard - Q&A format for memorization
• syllabus - Topic-wise study schedule

📚 Subjects:
CS - Computer Science | EE - Electrical Engg | ME - Mechanical Engg
CE - Civil Engg | EC - Electronics | IN - Instrumentation
"""
    await update.message.reply_text(help_text)


async def get_daily_study(update: Update, context: CallbackContext) -> None:
    """Send daily study material."""
    subject = GATE_SUBJECT.upper()

    if subject not in QUESTIONS:
        # Try to get from loaded data
        pass

    if STUDY_MODE == "mcq":
        await send_mcq_question(update, context, subject)
    elif STUDY_MODE == "flashcard":
        await send_flashcard(update, context, subject)
    else:
        await send_syllabus_topic(update, context, subject)


async def send_mcq_question(update: Update, context: CallbackContext, subject: str):
    """Send an MCQ question."""
    if not update.message:
        return

    # Get subject questions
    topics = QUESTIONS.get(subject, {})
    if not topics:
        await update.message.reply_text(f"⚠️ No questions loaded for subject: {subject}")
        return

    # Get all questions for this subject
    all_questions = []
    for topic, questions in topics.items():
        for q in questions:
            all_questions.append((topic, q))

    if not all_questions:
        await update.message.reply_text(f"⚠️ No MCQ questions available for {subject}")
        return

    # Select a question (cycle through to avoid repeats for the day)
    topic, q_data = random.choice(all_questions)

    question_text = f"📝 **GATE Question - {subject}**\n📚 *Topic: {topic}*\n\n**Q:** {q_data['question']}\n\n"
    for opt in q_data['options']:
        question_text += f"{opt}\n"
    question_text += f"\n💡 *Explanation: {q_data['explanation']}*"

    # Create answer buttons
    keyboard = [
        [InlineKeyboardButton("Check Answer", callback_data=f"answer_{q_data['answer']}")],
        [InlineKeyboardButton("Next Question", callback_data="next_mcq")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    if update.effective_message:
        await update.effective_message.reply_text(
            question_text,
            parse_mode="Markdown",
            reply_markup=reply_markup
        )


async def send_flashcard(update: Update, context: CallbackContext, subject: str):
    """Send a flashcard."""
    if not update.message:
        return

    topics = FLASHCARDS.get(subject, {})
    if not topics:
        await update.message.reply_text(f"⚠️ No flashcards loaded for subject: {subject}")
        return

    # Get all flashcards
    all_cards = []
    for topic, cards in topics.items():
        for card in cards:
            all_cards.append((topic, card))

    if not all_cards:
        await update.message.reply_text(f"⚠️ No flashcards available for {subject}")
        return

    topic, card = random.choice(all_cards)

    flashcard_text = f"🃏 **Flashcard - {subject}**\n📚 *Topic: {topic}*\n\n**Q:** {card['front']}\n\n*Click button to reveal answer...*"

    keyboard = [
        [InlineKeyboardButton("Show Answer", callback_data=f"card_{card['back']}")],
        [InlineKeyboardButton("Next Card", callback_data="next_card")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    if update.effective_message:
        await update.effective_message.reply_text(
            flashcard_text,
            parse_mode="Markdown",
            reply_markup=reply_markup
        )


async def send_syllabus_topic(update: Update, context: CallbackContext, subject: str):
    """Send a syllabus topic to study."""
    if not update.message:
        return

    syllabus_content = load_syllabus()

    # Simple topic extraction (in a real app, parse markdown sections)
    topics = {
        "CS": [
            "Engineering Mathematics",
            "Digital Logic",
            "Computer Organization",
            "Programming and Data Structures",
            "Algorithms",
            "Theory of Computation",
            "Compiler Design",
            "Operating System",
            "Databases",
            "Computer Networks",
            "Information Security"
        ],
        "EE": [
            "Electrical Engineering",
            "Electrical Machines",
            "Power Systems",
            "Power Electronics",
            "Control Systems",
            "Signals and Systems",
            "Analog Electronics"
        ],
        "ME": [
            "Applied Mechanics",
            "Mechanics of Solids",
            "Theory of Machines",
            "Machine Design",
            "Fluid Mechanics",
            "Heat Transfer",
            "Thermodynamics"
        ]
    }

    subject_topics = topics.get(subject, topics["CS"])
    current_topic = random.choice(subject_topics)

    syllabus_text = f"📚 **Syllabus Study - {subject}**\n\n**Focus Topic:** {current_topic}\n\n"

    # Add relevant content from syllabus
    if current_topic in syllabus_content:
        # Extract the topic section
        lines = syllabus_content.split('\n')
        in_topic = False
        for line in lines:
            if current_topic in line:
                in_topic = True
            if in_topic:
                syllabus_text += line + "\n"
                if line.startswith("##") and current_topic not in line:
                    break

    keyboard = [
        [InlineKeyboardButton("Next Topic", callback_data="next_topic")],
        [InlineKeyboardButton("View Full Syllabus", callback_data="full_syllabus")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    if update.effective_message:
        await update.effective_message.reply_text(
            syllabus_text,
            parse_mode="Markdown",
            reply_markup=reply_markup
        )


async def button_handler(update: Update, context: CallbackContext) -> None:
    """Handle button callbacks."""
    query = update.callback_query
    await query.answer()

    data = query.data

    if data == "next_mcq" or data.startswith("answer_"):
        await send_mcq_question(update, context, GATE_SUBJECT.upper())
    elif data == "next_card":
        await send_flashcard(update, context, GATE_SUBJECT.upper())
    elif data.startswith("card_"):
        answer = data.split("_", 1)[1]
        await query.edit_message_text(f"📘 Answer: {answer}\n\nClick 'Next Card' for another flashcard!")
    elif data == "next_topic":
        await send_syllabus_topic(update, context, GATE_SUBJECT.upper())
    elif data == "full_syllabus":
        syllabus = load_syllabus()
        await query.edit_message_text(f"📚 Full Syllabus Preview:\n\n{syllabus[:1000]}...")


async def progress_command(update: Update, context: CallbackContext) -> None:
    """Show study progress."""
    progress_text = f"""
📈 Study Progress Report

📅 Study Period: Until Feb 2026 (GATE Exam)

📊 Current Settings:
• Subject: {GATE_SUBJECT}
• Mode: {STUDY_MODE}
• Daily Time: {DAILY_TIME}

✅ Daily streak: Track your consistency!

📚 Questions Available:
"""

    total_questions = 0
    for subject, topics in QUESTIONS.items():
        subj_count = sum(len(qs) for qs in topics.values())
        progress_text += f"   • {subject}: {subj_count} questions\n"
        total_questions += subj_count

    progress_text += f"\n💡 Total: {total_questions} questions across all subjects"

    if update.effective_message:
        await update.effective_message.reply_text(progress_text)


async def materials_command(update: Update, context: CallbackContext) -> None:
    """Show available study materials."""
    materials_dir = DATA_DIR / "materials"

    text = "📚 **GATE Study Materials**\n\n"

    found_any = False

    # Check notes
    notes_dir = materials_dir / "notes"
    if notes_dir.exists():
        notes = [f.name for f in notes_dir.iterdir() if f.is_file()]
        if notes:
            found_any = True
            text += "📑 **Module Notes:**\n"
            for n in notes:
                text += f"• {n}\n"
            text += "\n"

    # Check PYQs
    pyqs_dir = materials_dir / "pyqs"
    if pyqs_dir.exists():
        pyqs = [f.name for f in pyqs_dir.iterdir() if f.is_file()]
        if pyqs:
            found_any = True
            text += "📄 **Previous Year Papers:**\n"
            for p in pyqs:
                text += f"• {p}\n"
            text += "\n"

    if not found_any:
        text += "⚠️ No PDF materials found in `data/materials/` yet.\n\n"
        text += "💡 **How to add materials:**\n"
        text += "1. Put your PDF notes in `data/materials/notes/` folder\n"
        text += "2. Put your PYQ papers in `data/materials/pyqs/` folder\n"
        text += "3. The bot will automatically list them here!"
    else:
        text += "*(Note: To get a file, type /get_file filename)*"

    if update.effective_message:
        await update.effective_message.reply_text(text, parse_mode="Markdown")


async def get_file_command(update: Update, context: CallbackContext) -> None:
    """Send a specific material file to the user."""
    if not context.args:
        await update.message.reply_text("Usage: /get_file <filename>")
        return

    filename = " ".join(context.args)
    materials_dir = DATA_DIR / "materials"

    # Search in all subdirectories
    target_file = None
    for root, dirs, files in os.walk(materials_dir):
        if filename in files:
            target_file = Path(root) / filename
            break

    if target_file and target_file.exists():
        await update.message.reply_document(document=open(target_file, 'rb'))
    else:
        await update.message.reply_text(f"❌ File '{filename}' not found. Use /materials to see available files.")


def schedule_daily_message():
    """Schedule the daily study message."""
    bot_token = os.getenv("BOT_TOKEN")
    user_id = int(os.getenv("USER_ID", "0"))
    subject = os.getenv("GATE_SUBJECT", "CS")
    mode = os.getenv("STUDY_MODE", "mcq")

    if not bot_token or not user_id:
        logger.warning("Bot token or user ID not configured - daily schedule disabled")
        return

    def send_daily():
        """Send daily study message."""
        try:
            import asyncio
            from telegram import Bot

            bot = Bot(token=bot_token)

            subject_data = QUESTIONS.get(subject, {})
            flashcards_data = FLASHCARDS.get(subject, {})

            if mode == "mcq":
                topics = list(subject_data.keys())
                if topics:
                    topic = random.choice(topics)
                    questions = subject_data[topic]
                    if questions:
                        q = random.choice(questions)
                        msg = f"""
🌅 Good morning! Here's your daily GATE question:

📝 **Q:** {q['question']}

{chr(10).join(q['options'])}

💡 Explanation: {q['explanation']}

Reply with the answer or type /daily for more!
"""
                        asyncio.run(bot.send_message(chat_id=user_id, text=msg, parse_mode="Markdown"))
            elif mode == "flashcard":
                topics = list(flashcards_data.keys())
                if topics:
                    topic = random.choice(topics)
                    cards = flashcards_data[topic]
                    if cards:
                        card = random.choice(cards)
                        msg = f"""
🌅 Good morning! Here's your daily flashcard:

🃏 **Q:** {card['front']}

Answer: {card['back']}

Reply with the answer or type /daily for more!
"""
                        asyncio.run(bot.send_message(chat_id=user_id, text=msg))

        except Exception as e:
            logger.error(f"Error sending daily message: {e}")

    # Schedule for daily time
    schedule.clear()
    schedule.every().day.at(DAILY_TIME).do(send_daily)

    logger.info(f"Scheduled daily message for {DAILY_TIME}")


async def main():
    """Main entry point for the bot."""
    if not BOT_TOKEN:
        logger.error("BOT_TOKEN not found in environment variables")
        return

    if not USER_ID:
        logger.warning("USER_ID not set - you won't receive automatic daily messages")

    # Create the Application
    application = ApplicationBuilder().token(BOT_TOKEN).build()

    # Add command handlers
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("daily", get_daily_study))
    application.add_handler(CommandHandler("progress", progress_command))
    application.add_handler(CommandHandler("materials", materials_command))
    application.add_handler(CommandHandler("get_file", get_file_command))
    application.add_handler(CallbackQueryHandler(button_handler))

    logger.info("BOT is starting...")

    # Run the bot
    await application.run_polling()


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())