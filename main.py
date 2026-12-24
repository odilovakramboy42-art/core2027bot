import os
import telebot

TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = 5124029855

bot = telebot.TeleBot(TOKEN)

movies = {}

@bot.message_handler(commands=['start'])
def start(message):
    bot.reply_to(message, "🎬 Kino botga xush kelibsiz!\nKino kodini yuboring.")

@bot.message_handler(commands=['admin'])
def admin(message):
    if message.from_user.id == ADMIN_ID:
        bot.reply_to(message, "Admin panel:\n/add - Kino qo'shish")
    else:
        bot.reply_to(message, "Ruxsat yo'q!")

@bot.message_handler(commands=['add'])
def add(message):
    if message.from_user.id != ADMIN_ID:
        return
    bot.reply_to(message, "Kino kodini yuboring:")

@bot.message_handler(func=lambda m: True)
def search(message):
    bot.reply_to(message, "Bu koddagi kino hali bazaga qo'shilmagan.")

bot.infinity_polling()
