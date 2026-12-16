
import os
import json
import base64
import requests
import telebot
from telebot import types

TOKEN = os.environ["BOT_TOKEN"].strip()
ADMIN_ID = int(os.environ["ADMIN_ID"].strip())
GITHUB_TOKEN = os.environ["GITHUB_TOKEN"].strip()
REPO = os.environ["GITHUB_REPOSITORY"].strip()

bot = telebot.TeleBot(TOKEN, threaded=False)

SITE = "https://evgenijzorov199-maker.github.io/nft-tg/"
API = f"https://api.github.com/repos/{REPO}/contents/winners.json"

HEADERS = {
    "Authorization": f"Bearer {GITHUB_TOKEN}",
    "Accept": "application/vnd.github+json",
    "X-GitHub-Api-Version": "2022-11-28"
}

states = {}

def is_admin(message):
    return (
        message.chat.type == "private"
        and message.from_user.id == ADMIN_ID
    )

def load_winners():
    r = requests.get(
        API,
        headers=HEADERS,
        params={"ref": "main"},
        timeout=20
    )

    print(f"GitHub GET: HTTP {r.status_code}", flush=True)

    r.raise_for_status()

    data = r.json()
    winners = json.loads(
        base64.b64decode(data["content"])
    )

    return winners, data["sha"]

def save_winners(winners, sha):
    content = base64.b64encode(
        json.dumps(
            winners,
            ensure_ascii=False,
            indent=2
        ).encode("utf-8")
    ).decode("ascii")

    r = requests.put(
        API,
        headers=HEADERS,
        json={
            "message": "Update winners",
            "content": content,
            "sha": sha,
            "branch": "main"
        },
        timeout=20
    )

    print(f"GitHub PUT: HTTP {r.status_code}", flush=True)

    r.raise_for_status()

def show_menu(message):
    states.pop(message.chat.id, None)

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

@bot.message_handler(commands=["start", "menu", "cancel"])
def start(message):
    if not is_admin(message):
        bot.reply_to(message, "🔒 Доступ запрещён")
        return

    show_menu(message)

@bot.message_handler(commands=["id"])
def get_id(message):
    if message.chat.type == "private":
        bot.reply_to(
            message,
            f"Ваш Telegram ID: {message.from_user.id}"
        )

@bot.message_handler(content_types=["text"])
def handler(message):
    if not is_admin(message):
        return

    chat = message.chat.id
    text = message.text.strip()

    try:
        if text == "🌐 Сайт":
            states.pop(chat, None)
            bot.reply_to(message, SITE)

        elif text == "🏆 Добавить победителя":
            states[chat] = "add"
            bot.reply_to(
                message,
                "Введите имя или @username победителя.\n"
                "Для отмены: /cancel"
            )

        elif text == "📋 Список победителей":
            states.pop(chat, None)
            winners, sha = load_winners()

            if not winners:
                bot.reply_to(
                    message,
                    "📭 Список пока пуст."
                )
                return

            result = "🏆 ПОБЕДИТЕЛИ NFT.tg\n\n"

            for i, winner in enumerate(winners, 1):
                result += f"{i}. {winner['name']}\n"

            for pos in range(0, len(result), 3500):
                bot.send_message(
                    chat, result[pos:pos + 3500]
                )

        elif text == "🗑 Удалить победителя":
            winners, sha = load_winners()

            if not winners:
                bot.reply_to(message, "Список пуст.")
                return

            states[chat] = ("delete", sha)
            result = "Введите номер для удаления:\n\n"

            for i, winner in enumerate(winners, 1):
                result += f"{i}. {winner['name']}\n"

            for pos in range(0, len(result), 3500):
                bot.send_message(
                    chat, result[pos:pos + 3500]
                )

        elif text == "📊 Статистика":
            states.pop(chat, None)
            winners, sha = load_winners()

            bot.reply_to(
                message,
                "📊 Статистика NFT.tg\n\n"
                f"🏆 Победителей: {len(winners)}"
            )

        elif states.get(chat) == "add":
            if not text or len(text) > 100:
                bot.reply_to(
                    message,
                    "Введите имя до 100 символов."
                )
                return

            winners, sha = load_winners()
            winners.append({"name": text})

            save_winners(winners, sha)
            states.pop(chat, None)

            bot.reply_to(
                message,
                f"✅ Победитель добавлен: {text}"
            )

        elif isinstance(states.get(chat), tuple):
            if not text.isdigit():
                bot.reply_to(
                    message,
                    "Введите номер победителя."
                )
                return

            winners, sha = load_winners()

            if sha != states[chat][1]:
                states.pop(chat, None)
                bot.reply_to(
                    message,
                    "Список изменился. Откройте удаление заново."
                )
                return

            number = int(text) - 1

            if number < 0 or number >= len(winners):
                bot.reply_to(message, "Неверный номер.")
                return

            removed = winners.pop(number)

            save_winners(winners, sha)
            states.pop(chat, None)

            bot.reply_to(
                message,
                f"✅ Удалён: {removed['name']}"
            )

        else:
            bot.reply_to(
                message,
                "Выберите действие в меню."
            )

    except requests.HTTPError as e:
        status = (
            e.response.status_code
            if e.response is not None
            else 0
        )

        errors = {
            401: "Недействительный токен GitHub.",
            403: "Недостаточно разрешений GitHub.",
            404: "Репозиторий или файл недоступен.",
            409: "Конфликт обновления файла.",
            422: "GitHub отклонил данные запроса.",
            429: "Превышен лимит запросов."
        }

        reason = errors.get(
            status,
            "Неизвестная ошибка GitHub."
        )

        print(
            f"GitHub HTTP error: {status}",
            flush=True
        )

        bot.reply_to(
            message,
            f"❌ Ошибка GitHub: {status}\n\n"
            f"{reason}"
        )

    except requests.RequestException as e:
        print(
            f"Network error: {type(e).__name__}",
            flush=True
        )

        bot.reply_to(
            message,
            "❌ Ошибка подключения к GitHub."
        )

    except Exception as e:
        print(
            f"Bot error: {type(e).__name__}",
            flush=True
        )

        bot.reply_to(
            message,
            f"❌ Ошибка: {type(e).__name__}"
        )

print("NFT.tg Admin Bot started", flush=True)

bot.infinity_polling()
