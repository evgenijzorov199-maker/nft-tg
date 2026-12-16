import os
import telebot

TOKEN = os.environ["BOT_TOKEN"]
bot = telebot.TeleBot(TOKEN)

@bot.message_handler(commands=["start", "help"])
def start(message):
    bot.reply_to(message, "🦉 NFT.tg | ADMIN PANEL\nБот работает!")

@bot.message_handler(commands=["id"])
def get_id(message):
    if message.chat.type == "private":
        bot.reply_to(message, f"Ваш Telegram ID: {message.from_user.id}")

bot.infinity_polling()
