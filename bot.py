import telebot
from telebot import types

# ---------- تنظیمات ----------
TOKEN = "8275637960:AAGVhL33pMp0vXRdgXzfaZqF5rYuHwDfrPw"
ADMIN_ID = 8588773170  # آیدی عددی خودت
# ------------------------------

bot = telebot.TeleBot(TOKEN)

# کاربران و چنل‌ها
allowed_users = set()
user_channels = {}  # {user_id: "@channel"}
forward_groups = []  # لیست گروه‌هایی که پیام فوروارد میشه

# ---------- پنل ادمین ----------
def admin_panel():
    kb = types.ReplyKeyboardMarkup(resize_keyboard=True)
    kb.add("➕ افزودن کاربر", "➖ حذف کاربر")
    kb.add("➕ افزودن گروه مقصد", "➖ حذف گروه مقصد")
    kb.add("📋 لیست کاربران")
    return kb

# ---------- شروع ربات ----------
@bot.message_handler(commands=["start"])
def start(msg):
    user_id = msg.from_user.id

    if user_id == ADMIN_ID:
        bot.send_message(msg.chat.id, "👑 پنل مدیریت", reply_markup=admin_panel())
        return

    if user_id not in allowed_users:
        bot.send_message(
            msg.chat.id,
            "❌ ربات برای شما فعال نیست\nبرای فعال‌سازی به @amele55 پیام دهید"
        )
        return

    bot.send_message(msg.chat.id, "✅ ربات برای شما فعال است\nآیدی چنل خودت رو با @ بفرست")

# ---------- دستورات دکمه‌ای ----------
@bot.message_handler(func=lambda m: m.text == "➕ افزودن کاربر")
def add_user(msg):
    if msg.from_user.id == ADMIN_ID:
        bot.send_message(msg.chat.id, "آیدی عددی کاربر رو ارسال کن")

@bot.message_handler(func=lambda m: m.text == "➖ حذف کاربر")
def remove_user(msg):
    if msg.from_user.id == ADMIN_ID:
        bot.send_message(msg.chat.id, "آیدی عددی کاربر رو برای حذف ارسال کن")

@bot.message_handler(func=lambda m: m.text == "📋 لیست کاربران")
def list_users(msg):
    if msg.from_user.id == ADMIN_ID:
        if not allowed_users:
            bot.send_message(msg.chat.id, "هیچ کاربری ثبت نشده")
        else:
            users = "\n".join([str(u) for u in allowed_users])
            bot.send_message(msg.chat.id, f"کاربران ثبت شده:\n{users}")

@bot.message_handler(func=lambda m: m.text == "➕ افزودن گروه مقصد")
def add_group(msg):
    if msg.from_user.id == ADMIN_ID:
        bot.send_message(msg.chat.id, "آیدی عددی گروه مقصد را ارسال کنید")

@bot.message_handler(func=lambda m: m.text == "➖ حذف گروه مقصد")
def remove_group(msg):
    if msg.from_user.id == ADMIN_ID:
        bot.send_message(msg.chat.id, "آیدی عددی گروه مقصد برای حذف را ارسال کنید")

# ---------- مدیریت پیام‌های عددی ----------
@bot.message_handler(func=lambda m: m.text and m.text.isdigit())
def handle_ids(msg):
    user_id = msg.from_user.id
    text = msg.text
    num = int(text)

    # افزودن کاربر
    if user_id == ADMIN_ID and "➕" in msg.reply_to_message.text if msg.reply_to_message else True:
        allowed_users.add(num)
        bot.send_message(msg.chat.id, f"✅ کاربر {num} اضافه شد")
        return

    # حذف کاربر
    if user_id == ADMIN_ID and "➖ حذف کاربر" in msg.reply_to_message.text if msg.reply_to_message else True:
        allowed_users.discard(num)
        bot.send_message(msg.chat.id, f"❌ کاربر {num} حذف شد")
        return

    # افزودن گروه
    if user_id == ADMIN_ID and "➕ افزودن گروه" in msg.reply_to_message.text if msg.reply_to_message else True:
        forward_groups.append(num)
        bot.send_message(msg.chat.id, f"✅ گروه {num} اضافه شد")
        return

    # حذف گروه
    if user_id == ADMIN_ID and "➖ حذف گروه" in msg.reply_to_message.text if msg.reply_to_message else True:
        if num in forward_groups:
            forward_groups.remove(num)
            bot.send_message(msg.chat.id, f"❌ گروه {num} حذف شد")
        return

# ---------- ثبت کانال توسط کاربر ----------
@bot.message_handler(func=lambda m: m.text and m.text.startswith("@"))
def register_channel(msg):
    user_id = msg.from_user.id
    if user_id in allowed_users:
        user_channels[user_id] = msg.text
        bot.send_message(msg.chat.id, f"✅ کانال {msg.text} ثبت شد")

# ---------- فوروارد پیام کانال به گروه‌ها ----------
@bot.channel_post_handler()
def forward(msg):
    for group in forward_groups:
        try:
            bot.forward_message(group, msg.chat.id, msg.message_id)
        except:
            pass

# ---------- اجرای ربات ----------
bot.infinity_polling()
