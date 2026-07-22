"""
Telegram-бот: фиксация клиента (тестовое задание).

/start → кнопка «Зафиксировать клиента» → телефон клиента → телефон риелтора → ФИО.
"""
from __future__ import annotations

import logging
import os
from pathlib import Path

from dotenv import load_dotenv
from telegram import KeyboardButton, ReplyKeyboardMarkup, ReplyKeyboardRemove, Update
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes,
    ConversationHandler,
    MessageHandler,
    filters,
)

from phone import PHONE_PROMPT, normalize_phone
from storage import client_exists, init_db, save_client

load_dotenv(Path(__file__).resolve().parent / ".env")

logging.basicConfig(
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    level=logging.INFO,
)
log = logging.getLogger("client-bot")

BTN_FIX = "Зафиксировать клиента"

CLIENT_PHONE, REALTOR_PHONE, CLIENT_NAME = range(3)


def main_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        [[KeyboardButton(BTN_FIX)]],
        resize_keyboard=True,
    )


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data.clear()
    await update.message.reply_text(
        "Привет! Нажмите кнопку, чтобы зафиксировать клиента.",
        reply_markup=main_keyboard(),
    )
    return ConversationHandler.END


async def begin_fix(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data.clear()
    await update.message.reply_text(
        "Шаг 1/3. Телефон клиента.\n" + PHONE_PROMPT,
        reply_markup=ReplyKeyboardRemove(),
    )
    return CLIENT_PHONE


async def client_phone(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    phone = normalize_phone(update.message.text)
    if not phone:
        await update.message.reply_text(
            "Не похоже на номер. Нужен формат +7XXXXXXXXXX.\n" + PHONE_PROMPT
        )
        return CLIENT_PHONE

    if client_exists(phone):
        await update.message.reply_text(
            "клиент уже в работе",
            reply_markup=main_keyboard(),
        )
        context.user_data.clear()
        return ConversationHandler.END

    context.user_data["client_phone"] = phone
    await update.message.reply_text(
        "Шаг 2/3. Телефон риелтора.\n" + PHONE_PROMPT
    )
    return REALTOR_PHONE


async def realtor_phone(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    phone = normalize_phone(update.message.text)
    if not phone:
        await update.message.reply_text(
            "Не похоже на номер. Нужен формат +7XXXXXXXXXX.\n" + PHONE_PROMPT
        )
        return REALTOR_PHONE

    context.user_data["realtor_phone"] = phone
    await update.message.reply_text("Шаг 3/3. ФИО клиента (полностью):")
    return CLIENT_NAME


async def client_name(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    name = (update.message.text or "").strip()
    if len(name) < 3 or not any(ch.isalpha() for ch in name):
        await update.message.reply_text(
            "Укажите ФИО текстом, минимум 3 символа (например: Иванов Иван Иванович)."
        )
        return CLIENT_NAME

    client_phone_val = context.user_data["client_phone"]
    if client_exists(client_phone_val):
        await update.message.reply_text(
            "клиент уже в работе",
            reply_markup=main_keyboard(),
        )
        context.user_data.clear()
        return ConversationHandler.END

    save_client(
        client_phone=client_phone_val,
        realtor_phone=context.user_data["realtor_phone"],
        client_name=name,
    )
    context.user_data.clear()
    await update.message.reply_text(
        "клиент зафиксирован",
        reply_markup=main_keyboard(),
    )
    return ConversationHandler.END


async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data.clear()
    await update.message.reply_text(
        "Отменено. Можете начать заново.",
        reply_markup=main_keyboard(),
    )
    return ConversationHandler.END


def build_app(token: str) -> Application:
    init_db()
    app = Application.builder().token(token).build()

    conv = ConversationHandler(
        entry_points=[MessageHandler(filters.Regex(f"^{BTN_FIX}$"), begin_fix)],
        states={
            CLIENT_PHONE: [MessageHandler(filters.TEXT & ~filters.COMMAND, client_phone)],
            REALTOR_PHONE: [MessageHandler(filters.TEXT & ~filters.COMMAND, realtor_phone)],
            CLIENT_NAME: [MessageHandler(filters.TEXT & ~filters.COMMAND, client_name)],
        },
        fallbacks=[CommandHandler("cancel", cancel), CommandHandler("start", start)],
        allow_reentry=True,
    )

    app.add_handler(CommandHandler("start", start))
    app.add_handler(conv)
    return app


def main() -> None:
    token = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
    if not token:
        raise SystemExit("Задайте TELEGRAM_BOT_TOKEN в .env")

    log.info("Bot starting…")
    app = build_app(token)
    app.run_polling(drop_pending_updates=True)


if __name__ == "__main__":
    main()
