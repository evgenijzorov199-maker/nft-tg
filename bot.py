import os
import telebot

TOKEN = os.environ["BOT_TOKEN"]

bot = telebot.TeleBot(TOKEN)

@bot.message_handler(commands=["start", "help"])
def start(message):
    bot.reply_to(message, "🦉 NFT.tg | ADMIN PANEL\nБот работает!")

@bot.message_handler(commands=["winner", "winners", "contest", "finish", "delete", "report", "stats"])
def commands(message):
    bot.reply_to(message, "⚙️ Функция пока не подключена.")

bot.infinity_polling()
