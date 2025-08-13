import logging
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

# === НАСТРОЙКИ ===
BOT_TOKEN = "8086537306:AAGBWegYWFI0OxESqPHICyTrlrpnanoRPdg"
# URL мини-аппа (должен совпадать с доменом, добавленным в BotFather -> Web App)
MINIAPP_URL = "https://czkexchangeminiapp.vercel.app/"  # например: https://app.yourdomain.com

logging.basicConfig(
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Отправляет просьбу поделиться номером телефона по /start."""
    user = update.effective_user
    logger.info("User %s started the bot.", user.id if user else "unknown")

    # Кнопка "Отправить номер" через запрос контакта
    contact_btn = KeyboardButton(text="📱 Отправить номер", request_contact=True)
    kb = ReplyKeyboardMarkup(
        [[contact_btn]],
        resize_keyboard=True,
        one_time_keyboard=True,  # клавиатура исчезнет после выбора
        input_field_placeholder="Нажмите, чтобы поделиться номером",
    )

    await update.effective_chat.send_message(
        "Привет! Чтобы продолжить, пожалуйста, отправьте свой номер телефона кнопкой ниже.",
        reply_markup=kb,
    )


async def handle_contact(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Ловит контакт, убирает клавиатуру и даёт инлайн-кнопку на мини-апп."""
    contact = update.effective_message.contact
    user = update.effective_user

    if not contact:
        return

    # Можно сохранить номер как вам нужно:
    phone = contact.phone_number
    logger.info("Got phone from user %s: %s", user.id if user else "unknown", phone)

    # Инлайн-кнопка, которая открывает WebApp (мини-апп)
    webapp_btn = InlineKeyboardButton(
        text="🚀 Открыть мини-апп",
        web_app=WebAppInfo(url=MINIAPP_URL),
    )
    inline_kb = InlineKeyboardMarkup([[webapp_btn]])

    # Убираем обычную клавиатуру
    await update.effective_chat.send_message(
        text="Спасибо! Номер получен ✅",
        reply_markup=ReplyKeyboardRemove(),
    )

    await update.effective_chat.send_message(
        text="Можете перейти в мини-апп:",
        reply_markup=inline_kb,
    )


def main() -> None:
    app = Application.builder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    # Контакт приходит как отдельный тип сообщения
    app.add_handler(MessageHandler(filters.CONTACT, handle_contact))

    # Запуск пуллинга
    app.run_polling(allowed_updates=["message"])


if __name__ == "__main__":
    main()
