import telebot
from telebot import types

# === Настройки ===
BOT_TOKEN = "8456489558:AAFnoBRm0TLrXqGPHEQTbPtuxm5IcYMw1P0"
ADMIN_ID = 5837679819
SUPPORT_USERNAME = "@mexik75"

bot = telebot.TeleBot(BOT_TOKEN)

# === Товары (UC и рубли) ===
products = [
    {"uc": 60, "price": 76},
    {"uc": 120, "price": 151},
    {"uc": 300, "price": 379},
    {"uc": 600, "price": 759},
    {"uc": 1500, "price": 1898},
    {"uc": 3000, "price": 3796},
    {"uc": 6000, "price": 7592},
    {"uc": 12000, "price": 15183},
    {"uc": 24300, "price": 21378},
]

# === Хранение выбора пользователей ===
user_cart = {}

# === Главные кнопки ===
def main_menu():
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("Магазин UC", callback_data="shop"))
    markup.add(types.InlineKeyboardButton("Сопроводы в Metro Royal", url="https://t.me/+YOqG0auGGw03ODcy"))
    markup.add(types.InlineKeyboardButton("Поддержка", url=f"https://t.me/{SUPPORT_USERNAME[1:]}"))
    return markup

# === Старт бота ===
@bot.message_handler(commands=['start'])
def start(message):
    user_cart[message.chat.id] = {"uc": 0, "price": 0}
    bot.send_message(message.chat.id, "Привет! Добро пожаловать в Metro Shop Trow1x 👇", reply_markup=main_menu())

# === Магазин ===
@bot.callback_query_handler(func=lambda call: call.data == "shop")
def shop(call):
    markup = types.InlineKeyboardMarkup(row_width=2)
    for p in products:
        markup.add(types.InlineKeyboardButton(f"{p['uc']} UC | {p['price']} руб", callback_data=f"buy_{p['uc']}"))
    markup.add(types.InlineKeyboardButton("Очистить выбор", callback_data="clear"))
    markup.add(types.InlineKeyboardButton("Оплатить / Перейти к оплате", callback_data="pay"))
    bot.edit_message_text(chat_id=call.message.chat.id, message_id=call.message.message_id,
                          text=f"Выбрано: {user_cart[call.message.chat.id]['uc']} UC | {user_cart[call.message.chat.id]['price']} руб",
                          reply_markup=markup)

# === Выбор товара ===
@bot.callback_query_handler(func=lambda call: call.data.startswith("buy_"))
def buy(call):
    uc = int(call.data.split("_")[1])
    user_cart[call.message.chat.id]['uc'] += uc
    # находим цену
    price = next(p['price'] for p in products if p['uc'] == uc)
    user_cart[call.message.chat.id]['price'] += price
    shop(call)

# === Очистка корзины ===
@bot.callback_query_handler(func=lambda call: call.data == "clear")
def clear(call):
    user_cart[call.message.chat.id] = {"uc": 0, "price": 0}
    shop(call)

# === Оплата ===
@bot.callback_query_handler(func=lambda call: call.data == "pay")
def pay(call):
    uc = user_cart[call.message.chat.id]['uc']
    price = user_cart[call.message.chat.id]['price']
    if uc == 0:
        bot.answer_callback_query(call.id, "Вы ничего не выбрали")
        return
    bot.send_message(call.message.chat.id, f"Спасибо! Ждите ответа администратора.")
    # уведомление админу
    bot.send_message(ADMIN_ID, f"📦 Новый заказ!\nОт: @{call.from_user.username}\nUC: {uc}\nЦена: {price} руб")
    # сброс корзины
    user_cart[call.message.chat.id] = {"uc": 0, "price": 0}
    bot.send_message(call.message.chat.id, "Вы вернулись в главное меню", reply_markup=main_menu())

# === Запуск бота ===
bot.infinity_polling()