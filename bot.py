import time
import json
import os
from telegram import Update
from telegram.ext import ApplicationBuilder, MessageHandler, ContextTypes, filters, CommandHandler

# === Настройки ===
TOKEN = "8240550215:AAG-9JP7qU-bim5JSBGyIWOeePKqANfh6Cs"
ADMIN_ID = 7705866455        # ID администратора
GROUP_ID = -1003044492525    # ID общего чата
COOLDOWN = 5 * 60            # 5 минут (в секундах)
COOLDOWN_FILE = "cooldowns.json"

# === Функции для работы с файлом ===

def load_cooldowns():
    """Загрузка файла с временем последнего сообщения пользователей"""
    if os.path.exists(COOLDOWN_FILE):
        with open(COOLDOWN_FILE, "r") as f:
            try:
                return json.load(f)
            except json.JSONDecodeError:
                return {}
    return {}

def save_cooldowns(data):
    """Сохранение данных о времени последнего сообщения"""
    with open(COOLDOWN_FILE, "w") as f:
        json.dump(data, f)

# === Загружаем данные ===
last_message_time = load_cooldowns()

async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /start"""
    await update.message.reply_text(
        "👋 Привет! Я бот для анонимных сообщений.\n\n"
        "Просто отправь мне текст, фото, видео, документ или голосовое сообщение, "
        "и я перешлю его анонимно в группу."
    )

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    user_id = str(user.id)  # ключ в JSON должен быть строкой
    now = time.time()

    # Проверка на частоту сообщений
    if user_id in last_message_time and now - last_message_time[user_id] < COOLDOWN:
        remaining = int(COOLDOWN - (now - last_message_time[user_id]))
        minutes = remaining // 60
        seconds = remaining % 60
        await update.message.reply_text(f"⏳ Вы можете отправить следующее сообщение через {minutes} мин {seconds} сек.")
        return

    # Обновляем время последнего сообщения
    last_message_time[user_id] = now
    save_cooldowns(last_message_time)

    # === Текст ===
    if update.message.text:
        text = update.message.text
        await context.bot.send_message(chat_id=GROUP_ID, text=f"✉️ Анонимное сообщение:\n{text}")

        await context.bot.send_message(
            chat_id=ADMIN_ID,
            text=f"📩 Автор: {user.first_name} (@{user.username or 'без username'})\n"
                 f"ID: {user.id}\n\nСообщение:\n{text}"
        )

    # === Фото ===
    elif update.message.photo:
        file_id = update.message.photo[-1].file_id
        caption = update.message.caption or ""
        await context.bot.send_photo(chat_id=GROUP_ID, photo=file_id, caption=f"📷 Анонимное фото\n{caption}")

        await context.bot.send_photo(
            chat_id=ADMIN_ID,
            photo=file_id,
            caption=f"📩 Автор: {user.first_name} (@{user.username or 'без username'})\n"
                    f"ID: {user.id}\n\n{caption}"
        )

    # === Видео ===
    elif update.message.video:
        file_id = update.message.video.file_id
        caption = update.message.caption or ""
        await context.bot.send_video(chat_id=GROUP_ID, video=file_id, caption=f"🎥 Анонимное видео\n{caption}")

        await context.bot.send_video(
            chat_id=ADMIN_ID,
            video=file_id,
            caption=f"📩 Автор: {user.first_name} (@{user.username or 'без username'})\n"
                    f"ID: {user.id}\n\n{caption}"
        )

    # === Документы ===
    elif update.message.document:
        file_id = update.message.document.file_id
        caption = update.message.caption or ""
        await context.bot.send_document(chat_id=GROUP_ID, document=file_id, caption=f"📎 Анонимный документ\n{caption}")

        await context.bot.send_document(
            chat_id=ADMIN_ID,
            document=file_id,
            caption=f"📩 Автор: {user.first_name} (@{user.username or 'без username'})\n"
                    f"ID: {user.id}\n\n{caption}"
        )

    # === Голосовые ===
    elif update.message.voice:
        file_id = update.message.voice.file_id
        await context.bot.send_voice(chat_id=GROUP_ID, voice=file_id, caption="🎤 Анонимное голосовое сообщение")

        await context.bot.send_voice(
            chat_id=ADMIN_ID,
            voice=file_id,
            caption=f"📩 Автор: {user.first_name} (@{user.username or 'без username'})\n"
                    f"ID: {user.id}"
        )

    else:
        await update.message.reply_text("⚠️ Я могу отправлять только текст, фото, видео, документы и голосовые сообщения.")


def main():
    app = ApplicationBuilder().token(TOKEN).build()

    # Обрабатываем команду /start отдельно
    app.add_handler(CommandHandler("start", start_command))
    
    # Обрабатываем ВСЕ остальные типы сообщений (текст, медиа и т.д.)
    app.add_handler(MessageHandler(filters.ALL, handle_message))

    print("✅ Бот запущен...")
    app.run_polling()


if __name__ == "__main__":
    main()