
import os
import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

import telebot

TOKEN = os.getenv("TOKEN")
ADMIN_ID = int(os.getenv("ADMIN_ID", "0"))

if not TOKEN:
    raise ValueError("TOKEN kiritilmagan!")

bot = telebot.TeleBot(TOKEN)

DATA_FILE = "movies.json"


def load_movies():
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as file:
            return json.load(file)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}


movies = load_movies()


def save_movies():
    with open(DATA_FILE, "w", encoding="utf-8") as file:
        json.dump(movies, file, ensure_ascii=False, indent=2)


class HealthHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"CORE-BOT IS RUNNING!")

    def log_message(self, *args):
        pass


def run_server():
    port = int(os.environ.get("PORT", 10000))
    HTTPServer(("0.0.0.0", port), HealthHandler).serve_forever()


@bot.message_handler(commands=["start"])
def start(message):
    bot.reply_to(
        message,
        "🎬 CORE-BOT ga xush kelibsiz!\n\n"
        "Kino kodini yuboring va kinoni oling."
    )


@bot.message_handler(commands=["add"])
def add_movie(message):
    if message.from_user.id != ADMIN_ID:
        return

    parts = message.text.split(maxsplit=1)

    if len(parts) < 2:
        bot.reply_to(message, "Namuna: /add 2003")
        return

    code = parts[1].strip()

    bot.reply_to(
        message,
        f"🎬 {code} kodi uchun videoni yuboring."
    )

    bot.register_next_step_handler(message, receive_video, code)


def receive_video(message, code):
    if message.from_user.id != ADMIN_ID:
        return

    if not message.video:
        bot.reply_to(message, "❌ Iltimos, video yuboring.")
        bot.register_next_step_handler(message, receive_video, code)
        return

    file_id = message.video.file_id

    bot.reply_to(
        message,
        "✍️ Endi kino haqida hikoya yozing."
    )

    bot.register_next_step_handler(
        message, save_story, code, file_id
    )


def save_story(message, code, file_id):
    if message.from_user.id != ADMIN_ID:
        return

    if not message.text or message.text.startswith("/"):
        bot.reply_to(message, "❌ Iltimos, kino hikoyasini matn qilib yozing.")
        bot.register_next_step_handler(
            message, save_story, code, file_id
        )
        return

    story = message.text.strip()

    movies[code] = {
        "file_id": file_id,
        "story": story
    }

    save_movies()

    bot.reply_to(
        message,
        f"✅ Kino muvaffaqiyatli saqlandi!\n\n"
        f"🎬 Kino kodi: {code}"
    )


@bot.message_handler(commands=["delete"])
def delete_movie(message):
    if message.from_user.id != ADMIN_ID:
        return

    parts = message.text.split(maxsplit=1)

    if len(parts) < 2:
        bot.reply_to(message, "Namuna: /delete 2003")
        return

    code = parts[1].strip()

    if code in movies:
        del movies[code]
        save_movies()
        bot.reply_to(message, f"🗑 {code} kodli kino o‘chirildi.")
    else:
        bot.reply_to(message, "❌ Bunday kino topilmadi.")


@bot.message_handler(
    content_types=["text"],
    func=lambda message: bool(message.text) and not message.text.startswith("/")
)
def search_movie(message):
    code = message.text.strip()

    if code in movies:
        movie = movies[code]

        bot.send_video(
            message.chat.id,
            movie["file_id"],
            caption=(
                f"🎬 CORE-BOT\n\n"
                f"🔢 Kino kodi: {code}\n\n"
                f"📖 Kino haqida:\n{movie['story']}"
            )[:1024]
        )
    else:
        bot.reply_to(
            message,
            "❌ Bunday kino topilmadi.\n"
            "Kodni tekshirib qayta yuboring."
        )


if __name__ == "__main__":
    threading.Thread(target=run_server, daemon=True).start()

    print("CORE-BOT ishga tushdi!")

    bot.infinity_polling(skip_pending=True, timeout=30)
