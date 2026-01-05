import telebot
from telebot import types

# ---------- تنظیمات ----------
TOKEN = " 8275637960:AAGVhL33pMp0vXRdgXzfaZqF5rYuHwDfrPw"
ADMIN_ID = 8588773170  # آیدی عددی خودت
# ------------------------------

bot = telebot.TeleBot(TOKEN)

# کاربران، چنل‌ها و گروه‌ها
allowed_users = set()
user_channels = {}  # {user_id: "@channel"}
forward_groups = []  # لیست گروه‌هایی که پیام فوروارد میشه

# ---------- پنل ادمین ----------
def admin_panel():
    kb = types.ReplyKeyboardMarkup(resize_keyboard=True)
    kb.add("➕ افزودن کاربر", "➖ حذف کاربر")
    kb.add("➕ افزودن گروه مقصد", "➖ حذف گروه مقصد")
    kb.add("➕ افزودن چنل", "➖ حذف چنل")
    kb.add("📋 لیست کاربران و گروه‌ها و چنل‌ها")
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

    bot.send_message(msg.chat.id, "✅ ربات برای شما فعال است\nلطفا آیدی کانال خود را با @ بفرستید")

# ---------- دکمه‌ها ----------
@bot.message_handler(func=lambda m: m.text == "➕ افزودن کاربر")
def add_user(msg):
    if msg.from_user.id == ADMIN_ID:
        bot.send_message(msg.chat.id, "لطفاً آیدی عددی کاربر را ارسال کنید")

@bot.message_handler(func=lambda m: m.text == "➖ حذف کاربر")
def remove_user(msg):
    if msg.from_user.id == ADMIN_ID:
        bot.send_message(msg.chat.id, "لطفاً آیدی عددی کاربر برای حذف را ارسال کنید")

@bot.message_handler(func=lambda m: m.text == "➕ افزودن گروه مقصد")
def add_group(msg):
    if msg.from_user.id == ADMIN_ID:
        bot.send_message(msg.chat.id, "لطفاً آیدی عددی گروه مقصد را ارسال کنید")

@bot.message_handler(func=lambda m: m.text == "➖ حذف گروه مقصد")
def remove_group(msg):
    if msg.from_user.id == ADMIN_ID:
        bot.send_message(msg.chat.id, "لطفاً آیدی عددی گروه مقصد برای حذف را ارسال کنید")

@bot.message_handler(func=lambda m: m.text == "➕ افزودن چنل")
def add_channel(msg):
    if msg.from_user.id == ADMIN_ID:
        bot.send_message(msg.chat.id, "لطفاً آیدی کانال با @ ارسال کنید (ربات باید ادمین باشد)")

@bot.message_handler(func=lambda m: m.text == "➖ حذف چنل")
def remove_channel(msg):
    if msg.from_user.id == ADMIN_ID:
        bot.send_message(msg.chat.id, "لطفاً آیدی کانال با @ برای حذف ارسال کنید")

@bot.message_handler(func=lambda m: m.text == "📋 لیست کاربران و گروه‌ها و چنل‌ها")
def list_all(msg):
    if msg.from_user.id == ADMIN_ID:
        users = "\n".join([str(u) for u in allowed_users]) if allowed_users else "هیچ کاربری ثبت نشده"
        groups = "\n".join([str(g) for g in forward_groups]) if forward_groups else "هیچ گروهی ثبت نشده"
        channels = "\n".join([str(c) for c in user_channels.values()]) if user_channels else "هیچ چنلی ثبت نشده"
        bot.send_message(msg.chat.id, f"👤 کاربران:\n{users}\n\n👥 گروه‌ها:\n{groups}\n\n📢 چنل‌ها:\n{channels}")

# ---------- مدیریت پیام‌های عددی ----------
@bot.message_handler(func=lambda m: m.text and m.text.isdigit())
def handle_ids(msg):
    user_id = msg.from_user.id
    num = int(msg.text)

    # اضافه کردن کاربر
    if user_id == ADMIN_ID and "آیدی عددی کاربر" in msg.reply_to_message.text if msg.reply_to_message else True:
        allowed_users.add(num)
        bot.send_message(msg.chat.id, f"✅ کاربر {num} اضافه شد")
        return

    # حذف کاربر
    if user_id == ADMIN_ID and "برای حذف را ارسال کنید" in msg.reply_to_message.text if msg.reply_to_message else True:
        if num in allowed_users:
            allowed_users.remove(num)
            bot.send_message(msg.chat.id, f"❌ کاربر {num} حذف شد")
        return

    # اضافه کردن گروه
    if user_id == ADMIN_ID and "گروه مقصد" in msg.reply_to_message.text if msg.reply_to_message else True:
        if num not in forward_groups:
            forward_groups.append(num)
            bot.send_message(msg.chat.id, f"✅ گروه {num} اضافه شد")
        return

    # حذف گروه
    if user_id == ADMIN_ID and "برای حذف را ارسال کنید" in msg.reply_to_message.text if msg.reply_to_message else True:
        if num in forward_groups:
            forward_groups.remove(num)
            bot.send_message(msg.chat.id, f"❌ گروه {num} حذف شد")
        return

# ---------- مدیریت کانال ----------
@bot.message_handler(func=lambda m: m.text and m.text.startswith("@"))
def handle_channels(msg):
    user_id = msg.from_user.id
    ch_id = msg.text

    # فقط کاربر ادمین یا کاربر اضافه شده میتونه کانال ثبت کنه
    if user_id == ADMIN_ID:
        user_channels[user_id] = ch_id
        bot.send_message(msg.chat.id, f"✅ کانال {ch_id} ثبت شد")
        return

    if user_id in allowed_users:
        # بررسی اینکه ربات ادمین کانال هست (آسان‌ترین روش: تلاش برای ارسال پیام تست)
        try:
            bot.send_message(ch_id, "✅ ربات فعال شد")
            user_channels[user_id] = ch_id
            bot.send_message(msg.chat.id, f"✅ کانال {ch_id} ثبت شد")
        except:
            bot.send_message(msg.chat.id, "❌ ربات ادمین نیست یا کانال اشتباه است")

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
