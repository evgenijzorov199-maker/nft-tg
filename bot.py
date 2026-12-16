import os
import telebot

TOKEN = os.environ["BOT_TOKEN"]
ADMIN_ID = int(os.environ["ADMIN_ID"])

bot = telebot.TeleBot(TOKEN)

def is_admin(message):
    return (
        message.chat.type == "private"
        and message.from_user.id == ADMIN_ID
    )

@bot.message_handler(commands=["start", "help"])
def start(message):
    if not is_admin(message):
        bot.reply_to(message, "🔒 Доступ запрещён")
        return

    bot.reply_to(
        message,
        "🦉 NFT.tg | ADMIN PANEL\n"
        "✅ Доступ администратора разрешён"
    )

@bot.message_handler(commands=["id"])
def get_id(message):
    if message.chat.type == "private":
        bot.reply_to(
            message,
            f"Ваш Telegram ID: {message.from_user.id}"
        )

bot.infinity_polling()
