import telebot
import os
import sqlite3
import random
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton

TOKEN = os.getenv("TOKEN")
bot = telebot.TeleBot(TOKEN)

conn = sqlite3.connect("game.db", check_same_thread=False)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY,
    balance INTEGER DEFAULT 0
)
""")
conn.commit()

def register(user_id):
    cursor.execute("SELECT * FROM users WHERE user_id=?", (user_id,))
    if cursor.fetchone() is None:
        cursor.execute("INSERT INTO users (user_id,balance) VALUES (?,0)", (user_id,))
        conn.commit()

def menu():
    markup = InlineKeyboardMarkup()
    markup.row(InlineKeyboardButton("⛏ تعدين", callback_data="mine"))
    markup.row(InlineKeyboardButton("💰 رصيد", callback_data="bal"))
    return markup

@bot.message_handler(commands=['start'])
def start(message):
    register(message.chat.id)
    bot.send_message(message.chat.id,"🔥 مرحبا بك في Sivala Game",reply_markup=menu())

@bot.callback_query_handler(func=lambda call: True)
def callback(call):
    user_id = call.message.chat.id

    if call.data == "mine":
        reward = random.randint(5,15)
        cursor.execute("UPDATE users SET balance = balance + ? WHERE user_id=?", (reward,user_id))
        conn.commit()
        bot.answer_callback_query(call.id,f"ربحت {reward} نقطة 🎉")

    if call.data == "bal":
        cursor.execute("SELECT balance FROM users WHERE user_id=?", (user_id,))
        bal = cursor.fetchone()[0]
        bot.send_message(user_id,f"💰 رصيدك: {bal}")

bot.polling()
