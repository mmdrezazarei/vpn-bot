from telegram import (
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    ReplyKeyboardMarkup,
    KeyboardButton
)
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    ContextTypes,
    filters
)
import os
BOT_TOKEN = "8380248659:AAGI8sgwY_9mrsYzN7kmhtT2-Iid27F2xYM"
CHANNEL_USERNAME = "@dastras_vpn"
SUPPORT_ID = "@Dastresvpn"

BOT_TOKEN = os.getenv("BOT_TOKEN", "8380248659:AAGI8sgwY_9mrsYzN7kmhtT2-Iid27F2xYM")
CHANNEL_USERNAME = os.getenv("CHANNEL_USERNAME", "@dastras_vpn")
SUPPORT_ID = os.getenv("SUPPORT_ID", "@Dastresvpn")

# بررسی عضویت در کانال
async def check_membership(user_id, bot):
    try:
        member = await bot.get_chat_member(CHANNEL_USERNAME, user_id)
        return member.status in ['member', 'administrator', 'creator']
    except:
        return False

# منوی شیشه‌ای پایین صفحه
def get_main_keyboard():
    keyboard = [
        [KeyboardButton("🏷️ استعلام قیمت"), KeyboardButton("📢 دعوت از دوستان")],
        [KeyboardButton("👨‍💻 پشتیبانی"), KeyboardButton("⬅️ بازگشت به خانه")]
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)

# فرمان /start
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if await check_membership(user_id, context.bot):
        keyboard = [
            [InlineKeyboardButton("📶 ایرانسل", callback_data="irancell")],
            [InlineKeyboardButton("📱 همراه اول", callback_data="mci")]
        ]
        await update.message.reply_text(
            "اپراتور خود را انتخاب کنید:",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )
        # نمایش منوی شیشه‌ای
        await update.message.reply_text(
            "از منوی زیر می‌تونی سایر گزینه‌ها رو انتخاب کنی:",
            reply_markup=get_main_keyboard()
        )
    else:
        await update.message.reply_text(f"""برای استفاده از ربات، لطفاً ابتدا در کانال ما عضو شوید:
{CHANNEL_USERNAME}

سپس دوباره دستور /start را ارسال کنید.""")

# دکمه‌های inline انتخاب اپراتور و سیستم‌عامل
async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    data = query.data
    await query.answer()

    if data in ["irancell", "mci"]:
        context.user_data["operator"] = data
        keyboard = [
            [InlineKeyboardButton("📱 اندروید", callback_data="android")],
            [InlineKeyboardButton("🍎 آیفون", callback_data="ios")],
            [InlineKeyboardButton("💻 ویندوز", callback_data="windows")],
            [InlineKeyboardButton("🖥 مک", callback_data="mac")]
        ]
        await query.edit_message_text("سیستم عامل خود را انتخاب کنید:", reply_markup=InlineKeyboardMarkup(keyboard))

    elif data in ["android", "ios", "windows", "mac"]:
        operator = context.user_data.get("operator", "irancell")
        price = "100,000 تومان" if operator == "irancell" else "130,000 تومان"
        await query.edit_message_text(
            f"""✅ پلن انتخابی: یک ماهه نامحدود
اپراتور: {"ایرانسل" if operator == "irancell" else "همراه اول"}
پلتفرم: {data.upper()}
💳 مبلغ: {price}

لطفاً جهت تسویه حساب و دریافت فایل کانفیگ به پشتیبانی پیام دهید:

{SUPPORT_ID}"""
        )

# مدیریت منوی شیشه‌ای (دکمه‌های پایین صفحه)
async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text

    if text == "🏷️ استعلام قیمت":
        await update.message.reply_text("💰 قیمت‌ها:\n- ایرانسل: 100,000 تومان\n- همراه اول: 130,000 تومان")

    elif text == "📢 دعوت از دوستان":
        bot_username = (await context.bot.get_me()).username
        invite_link = f"https://t.me/{bot_username}?start={update.effective_user.id}"
        await update.message.reply_text(
            f"""📢 لینک دعوت شما:

{invite_link}

🎁 در صورتی که دوستان‌تان با این لینک وارد بات شوند و پلن خریداری کنند،
آی‌دی خود را به پشتیبانی ({SUPPORT_ID}) ارسال کنید و یک کانفیگ نامحدود رایگان هدیه بگیرید!"""
        )

    elif text == "👨‍💻 پشتیبانی":
        await update.message.reply_text(f"برای ارتباط با پشتیبانی، لطفاً به {SUPPORT_ID} پیام دهید.")

    elif text == "⬅️ بازگشت به خانه":
        await start(update, context)

    else:
        await update.message.reply_text("گزینه‌ی نامعتبر. لطفاً از منوی پایین استفاده کنید.")

# اجرای بات
if __name__ == "__main__":
    app = ApplicationBuilder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(button_handler))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))

    print("Bot is running...")
    app.run_polling()
