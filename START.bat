@echo off
chcp 65001 >nul
cd /d "%~dp0"

if not exist .env (
  echo Скопируйте .env.example в .env и вставьте TELEGRAM_BOT_TOKEN от @BotFather
  pause
  exit /b 1
)

python -m pip install -r requirements.txt -q
python bot.py
