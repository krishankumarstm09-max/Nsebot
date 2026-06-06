import telebot
import os
import psycopg2
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton

# ================= CONFIG =================
TOKEN = "8818868187:AAFgcsAFakShFYkZCxG16Vj4PA44qmxJeFk"
ADMIN_USERNAME = "Rolex8433"

bot = telebot.TeleBot(TOKEN)

# ================= CHANNELS =================
CHANNELS = [
    "https://t.me/+LIES_Z5lPYJjMWY1",
    "https://t.me/+10Z49fv7njVmNzU1"
]

# ================= DATABASE =================
conn = psycopg2.connect(os.environ["DATABASE_URL"])
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    user_id BIGINT PRIMARY KEY,
    username TEXT
)
""")
conn.commit()

def save_user(user):
    cursor.execute("""
        INSERT INTO users (user_id, username)
        VALUES (%s, %s)
        ON CONFLICT (user_id)
        DO UPDATE SET username = EXCLUDED.username
    """, (
        user.id,
        user.username or "NoUsername"
    ))
    conn.commit()

def get_users():
    cursor.execute("SELECT user_id FROM users")
    return cursor.fetchall()

def total_users():
    cursor.execute("SELECT COUNT(*) FROM users")
    return cursor.fetchone()[0]

# ================= CHECK JOIN =================
def check_join(user_id):
    missing = []

    for ch in CHANNELS:
        try:
            m = bot.get_chat_member(ch, user_id)
            if m.status not in ["member", "administrator", "creator"]:
                missing.append(ch)
        except:
            missing.append(ch)

    return missing

# ================= USER BUTTONS =================
def verify_buttons():
    markup = InlineKeyboardMarkup()

    markup.add(
        InlineKeyboardButton("🔗 Join Channel 1", url=CHANNELS[0]),
        InlineKeyboardButton("🔗 Join Channel 2", url=CHANNELS[1])
    )

    markup.add(
        InlineKeyboardButton("𝗩𝗲𝗿𝗶𝗳𝘆🔐", callback_data="verify")
    )

    return markup

# ================= ADMIN UI PANEL =================
def admin_panel():
    markup = InlineKeyboardMarkup()

    markup.add(
        InlineKeyboardButton("👥 Users", callback_data="users"),
        InlineKeyboardButton("📊 Stats", callback_data="stats")
    )

    markup.add(
        InlineKeyboardButton("📢 Broadcast", callback_data="broadcast")
    )

    return markup

# ================= START (YOUR EXACT MESSAGE) =================
@bot.message_handler(commands=['start'])
def start(message):

    save_user(message.from_user)

    text = """
👋 𝗛𝗘𝗬 𝗨𝗦𝗘𝗥, 𝗪𝗘𝗟𝗖𝗢𝗠𝗘 𝗧𝗢 𝗣𝗥𝗜𝗬𝗔 𝗧𝗜𝗪𝗔𝗥𝗜 𝗡𝗦𝗘!!

🤑 𝗝𝗢𝗜𝗡 2 𝗥𝗘𝗤𝗨𝗜𝗥𝗘𝗗 𝗖𝗛𝗔𝗡𝗡𝗘𝗟𝗦 𝗔𝗡𝗗 𝗚𝗘𝗧 180₹

👉 𝗖𝗟𝗜𝗖𝗞 𝗢𝗡 𝗝𝗢𝗜𝗡 𝗔𝗡𝗗 𝗠𝗨𝗦𝗧 𝗝𝗢𝗜𝗡 𝗔𝗟𝗟 𝗖𝗛𝗔𝗡𝗡𝗘𝗟𝗦 𝗧𝗢 𝗨𝗡𝗟𝗢𝗖𝗞 𝗕𝗢𝗧

🤗 𝗔𝗙𝗧𝗘𝗥 𝗝𝗢𝗜𝗡𝗜𝗡𝗚, 𝗖𝗟𝗜𝗖𝗞 𝗩𝗘𝗥𝗜𝗙𝗬 🤑
"""

    missing = check_join(message.from_user.id)

    if missing:
        text += "\n\n❌ Join channels first"

    bot.send_message(message.chat.id, text, reply_markup=verify_buttons())

# ================= VERIFY (YOUR EXACT TEXT) =================
@bot.callback_query_handler(func=lambda call: call.data == "verify")
def verify(call):

    missing = check_join(call.from_user.id)

    if not missing:
        bot.answer_callback_query(call.id, "𝗩𝗲𝗿𝗶𝗳𝗶𝗲𝗱 🔐")
        bot.send_message(call.message.chat.id, "🎉 Access Granted!")
    else:
        bot.answer_callback_query(call.id, "Join First")
        bot.send_message(call.message.chat.id,
            "❌ Please join all channels",
            reply_markup=verify_buttons()
        )

# ================= ADMIN =================
@bot.message_handler(commands=['admin'])
def admin(message):

    if message.from_user.username != ADMIN_USERNAME:
        return bot.reply_to(message, "❌ Access Denied")

    bot.send_message(message.chat.id,
        "👑 PRO ADMIN PANEL 🚀",
        reply_markup=admin_panel()
    )

# ================= CALLBACK HANDLER =================
@bot.callback_query_handler(func=lambda call: True)
def callback(call):

    if call.data == "users":
        bot.send_message(call.message.chat.id,
            f"👥 Total Users: {total_users()}"
        )

    elif call.data == "stats":
        bot.send_message(call.message.chat.id,
            f"📊 LIVE STATS\n\n👥 Users: {total_users()}"
        )

    elif call.data == "broadcast":
        msg = bot.send_message(call.message.chat.id,
            "📢 Send message/photo/video\nFormat:\nText | ButtonName:https://link"
        )
        bot.register_next_step_handler(msg, send_broadcast)

# ================= BUTTON PARSER =================
def parse_buttons(text):
    markup = None

    if "|" in text:
        msg, btns = text.split("|", 1)

        markup = InlineKeyboardMarkup()
        row = []

        for b in btns.split(","):
            if ":" in b:
                name, link = b.split(":", 1)
                row.append(InlineKeyboardButton(name.strip(), url=link.strip()))

        if row:
            markup.add(*row)

        return msg.strip(), markup

    return text, None

# ================= BROADCAST =================
def send_broadcast(message):

    users = get_users()
    sent, fail = 0, 0

    # TEXT
    if message.text and not message.photo and not message.video:

        text, markup = parse_buttons(message.text)

        for u in users:
            try:
                bot.send_message(u[0], text, reply_markup=markup)
                sent += 1
            except:
                fail += 1

    # PHOTO
    elif message.photo:

        file_id = message.photo[-1].file_id
        caption, markup = parse_buttons(message.caption or "")

        for u in users:
            try:
                bot.send_photo(u[0], file_id, caption=caption, reply_markup=markup)
                sent += 1
            except:
                fail += 1

    # VIDEO
    elif message.video:

        file_id = message.video.file_id
        caption, markup = parse_buttons(message.caption or "")

        for u in users:
            try:
                bot.send_video(u[0], file_id, caption=caption, reply_markup=markup)
                sent += 1
            except:
                fail += 1

    bot.send_message(message.chat.id,
        f"📢 Broadcast Done\nSent: {sent} Failed: {fail}"
    )

# ================= RUN =================
print("🚀 FINAL PRO UI BOT RUNNING")
bot.infinity_polling(skip_pending=True)
