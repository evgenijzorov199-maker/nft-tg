import os
import telebot
from telebot import types

TOKEN = os.environ["BOT_TOKEN"]
ADMIN_ID = int(os.environ["ADMIN_ID"])

bot = telebot.TeleBot(TOKEN)

def is_admin(message):
    return (
        message.chat.type == "private"
        and message.from_user.id == ADMIN_ID
    )

@bot.message_handler(commands=["start", "menu"])
def start(message):
    if not is_admin(message):
        bot.reply_to(message, "🔒 Доступ запрещён")
        return

    menu = types.ReplyKeyboardMarkup(
        resize_keyboard=True
    )

    menu.row("🏆 Добавить победителя")
    menu.row("📋 Список победителей")
    menu.row("🗑 Удалить победителя")
    menu.row("📊 Статистика", "🌐 Сайт")

    bot.send_message(
        message.chat.id,
        "🦉 NFT.tg | ADMIN PANEL\n\n"
        "✅ Доступ администратора разрешён\n\n"
        "Выберите действие:",
        reply_markup=menu
    )

@bot.message_handler(commands=["id"])
def get_id(message):
    if message.chat.type == "private":
        bot.reply_to(
            message,
            f"Ваш Telegram ID: {message.from_user.id}"
        )

@bot.message_handler(content_types=["text"])
def menu_handler(message):
    if not is_admin(message):
        return

    if message.text == "🌐 Сайт":
        bot.reply_to(
            message,
            "https://evgenijzorov199-maker.github.io/nft-tg/"
        )
    else:
        bot.reply_to(
            message,
            "⚙️ Функция пока настраивается"
        )

bot.infinity_polling()
