
import os
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

import telebot

TOKEN = os.getenv("TOKEN")
ADMIN_ID = int(os.getenv("ADMIN_ID", "0"))

if not TOKEN:
    raise ValueError("TOKEN kiritilmagan!")

bot = telebot.TeleBot(TOKEN)
movies = {}


class HealthHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"CORE-BOT IS RUNNING!")

    def log_message(self, *args):
        pass


def run_server():
    port = int(os.environ.get("PORT", 10000))
    server = HTTPServer(("0.0.0.0", port), HealthHandler)
    server.serve_forever()


@bot.message_handler(commands=["start"])
def start(message):
    bot.reply_to(
        message,
        "🎬 CORE-BOT ga xush kelibsiz!\n\n"
        "Kino kodini yuboring va kinoni oling.\n\n"
        "Admin uchun: /add kod"
    )


@bot.message_handler(commands=["add"])
def add_movie(message):
    if message.from_user.id != ADMIN_ID:
        return

    parts = message.text.split(maxsplit=1)

    if len(parts) < 2:
        bot.reply_to(message, "Namuna: /add 8183")
        return

    code = parts[1].strip()
    bot.reply_to(
        message,
        f"🎬 {code} kodi uchun videoni yuboring."
    )
    bot.register_next_step_handler(
        message, save_movie, code
    )


def save_movie(message, code):
    if message.from_user.id != ADMIN_ID:
        return

    if message.video:
        movies[code] = message.video.file_id
        bot.reply_to(
            message,
            f"✅ CORE-BOT\n\n"
            f"🎬 Kino kodi: {code}\n"
            f"📥 Muvaffaqiyatli saqlandi!"
        )
    else:
        bot.reply_to(
            message,
            "❌ Iltimos, video yuboring."
        )


@bot.message_handler(
    content_types=["text"],
    func=lambda message: True
)
def search_movie(message):
    code = message.text.strip()

    if code in movies:
        bot.send_video(
            message.chat.id,
            movies[code],
            caption=f"🎬 CORE-BOT\n\nKino kodi: {code}"
        )
    else:
        bot.reply_to(
            message,
            "❌ Bunday kino topilmadi.\n"
            "Kodni tekshirib qayta yuboring."
        )


if __name__ == "__main__":
    threading.Thread(
        target=run_server,
        daemon=True
    ).start()

    print("CORE-BOT ishga tushdi!")

    bot.infinity_polling(
        skip_pending=True,
        timeout=30
    )
