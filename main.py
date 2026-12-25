
import os
import telebot

TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = 5124029855

bot = telebot.TeleBot(TOKEN)

movies = {}

@bot.message_handler(commands=['start'])
def start(message):
    bot.reply_to(message, "🎬 CORE-KINO botiga xush kelibsiz!\n\nKino kodini yuboring.")

@bot.message_handler(commands=['add'])
def add(message):
    if message.from_user.id != ADMIN_ID:
        return

    try:
        code = message.text.split()[1]
        bot.reply_to(message, f"🎬 {code} kodi uchun kinoni video qilib yuboring.")
        bot.register_next_step_handler(message, save_movie, code)
    except:
        bot.reply_to(message, "Namuna: /add 8183")

def save_movie(message, code):
    if message.video:
        movies[code] = message.video.file_id
        bot.reply_to(message, f"✅ Kino {code} kodi bilan saqlandi!")
    else:
        bot.reply_to(message, "Iltimos, video yuboring.")

@bot.message_handler(func=lambda message: True)
def search(message):
    code = message.text.strip()
    if code in movies:
        bot.send_video(message.chat.id, movies[code])
    else:
        bot.reply_to(message, "❌ Bunday koddagi kino topilmadi.")

bot.infinity_polling()

