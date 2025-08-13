import os
import asyncio
import logging
import telegram  # только для вывода версии PTB в логи
from telegram import (
    Update,
    KeyboardButton,
    ReplyKeyboardMarkup,
    ReplyKeyboardRemove,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
    WebAppInfo,
)
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

# === ЛОГИРОВАНИЕ ===
logging.basicConfig(
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)
logger.info(f"PTB version: {telegram.__version__}")

# === НАСТРОЙКИ ===
# В Render → Environment добавь BOT_TOKEN=<твой_токен>; в коде не храним!
BOT_TOKEN = os.environ.get("BOT_TOKEN")
if not BOT_TOKEN:
    raise RuntimeError("Переменная окружения BOT_TOKEN не задана")

# URL мини-аппа
MINIAPP_URL = "https://czkexchangeminiapp.vercel.app/"

# === ХЕНДЛЕРЫ ===
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user = update.effective_user
    logger.info("User %s started the bot.", user.id if user else "unknown")

    contact_btn = KeyboardButton(text="📱 Отправить номер", request_contact=True)
    kb = ReplyKeyboardMarkup(
        [[contact_btn]],
        resize_keyboard=True,
        one_time_keyboard=True,
        input_field_placeholder="Нажмите, чтобы поделиться номером",
    )

    await update.effective_chat.send_message(
        "Привет! Чтобы продолжить, пожалуйста, отправьте свой номер телефона кнопкой ниже.",
        reply_markup=kb,
    )

async def handle_contact(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    contact = update.effective_message.contact
    user = update.effective_user
    if not contact:
        return

    phone = contact.phone_number
    logger.info("Got phone from user %s: %s", user.id if user else "unknown", phone)

    webapp_btn = InlineKeyboardButton(
        text="🚀 Открыть мини-апп",
        web_app=WebAppInfo(url=MINIAPP_URL),
    )
    inline_kb = InlineKeyboardMarkup([[webapp_btn]])

    await update.effective_chat.send_message(
        text="Спасибо! Номер получен ✅",
        reply_markup=ReplyKeyboardRemove(),
    )
    await update.effective_chat.send_message(
        text="Можете перейти в мини-апп:",
        reply_markup=inline_kb,
    )

async def on_error(update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
    logger.exception("Unhandled error: %s", context.error)

# === MAIN ===
def main() -> None:
    app = Application.builder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.CONTACT, handle_contact))
    app.add_error_handler(on_error)

    # Снимаем вебхук перед polling, чтобы не было конфликта getUpdates
    asyncio.run(app.bot.delete_webhook(drop_pending_updates=True))
    logger.info("Webhook deleted, starting polling...")

    app.run_polling(allowed_updates=["message"])

if __name__ == "__main__":
    main()
