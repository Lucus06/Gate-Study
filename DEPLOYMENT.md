# Deployment Options for GATE Study Bot

## Option 1: Cloud Deployment (Recommended - Always On)

### Deploy to Render.com (Free Tier)
Render provides a free tier with 750 hours/month (enough for always-on).

**Steps:**
1. Push code to GitHub:
```bash
git init
git add .
git commit -m "GATE Study Bot"
git remote add origin https://github.com/yourusername/gate-bot.git
git push -u origin main
```

2. Create `render.yaml`:
```yaml
services:
  - type: background
    name: gate-study-bot
    env: python
    buildCommand: pip install -r requirements.txt
    startCommand: python scheduler.py
```

3. Go to [render.com](https://render.com) → New → Web Service from GitHub
4. Set environment variables in Render dashboard:
   - `BOT_TOKEN` = your token
   - `USER_ID` = your user ID
   - `DAILY_TIME` = 09:00
   - `GATE_SUBJECT` = CS
   - `STUDY_MODE` = mcq

**Pros:** Free, always on, auto-upgrades
**Cons:** Limited to 750 hrs/month (but that's 24/7/365)

---

## Option 2: Railway.app (Free Tier)

**Steps:**
1. Go to [railway.app](https://railway.app)
2. Create new project → Deploy from GitHub
3. Add environment variables
4. Set start command: `python scheduler.py`

---

## Option 3: PythonAnywhere (Free)

**Steps:**
1. Sign up at [pythonanywhere.com](https://www.pythonanywhere.com)
2. Upload files via Files tab
3. Install packages in Bash console:
   ```
   pip install python-telegram-bot python-dotenv schedule
   ```
4. Set up scheduled task:
   - Go to "Tasks" tab
   - Add: Daily → `python /path/to/scheduler.py`

---

## Option 4: VPS/Dedicated Server

If you have a cloud server (AWS EC2, DigitalOcean, etc):

**Deploy script:**
```bash
# On VPS
git clone https://github.com/yourusername/gate-bot.git
cd gate-bot
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
nohup python scheduler.py &
```

---

## Option 5: Use Your PC with Task Scheduler

If you *must* use your local PC:

**Windows Task Scheduler:**
1. Open Task Scheduler
2. Create Basic Task
3. Triggers: "At startup" or specific time daily
4. Action: "Start a program"
5. Program: `D:\GATE BOTT\run_bot.bat`

**Auto-start on Windows login:**
- Place shortcut of `run_bot.bat` in `Win + R` → `shell:startup`

---

## Summary

| Option | Always On | Setup Difficulty | Cost |
|--------|-----------|------------------|------|
| Render/Railway | ✅ Yes | Medium | Free |
| PythonAnywhere | ✅ Yes | Easy | Free |
| Local PC | ❌ Requires PC on | Easy | Free |
| VPS Server | ✅ Yes | Hard | $5+/month |

## Recommendation

**Use Render.com or Railway.app** - they provide:
- Free tier sufficient for background bots
- No maintenance needed
- Messages sent daily at your specified time
- Works even when your PC is off

---

## How It Works

Once deployed to cloud:
1. Bot runs 24/7 on the server
2. At `DAILY_TIME` (e.g., 09:00), it sends your daily question
3. You receive it in Telegram regardless of your PC status
4. Bot keeps running until you stop it

The bot uses the Telegram Bot API to send messages - no polling from user side needed.