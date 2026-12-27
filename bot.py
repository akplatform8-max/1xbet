import json
import logging
import os
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update, WebAppInfo
from telegram.ext import Application, CommandHandler, ContextTypes, MessageHandler, filters

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)

BOT_TOKEN = os.getenv("BOT_TOKEN", "9102697311:AAEFtOxaFpkbqF7EcdAtXtZMN4LXQ59qtbY")
ADMIN_ID = 9150031742
REF_URL = "https://reffpa.com/L?tag=d_697513m_17637c_&site=697513&ad=17637"
CONFIG_FILE = "xbet_promo_config.json"
DEFAULT_BANNER = "37341.jpg"

DEFAULT_CAPTION = (
    "1xbet হচ্ছে বিশ্বের সেরা বেটিং এক্সচেঞ্জ প্লাটফর্ম📊\n\n"
    "➤922922 প্রোমো কোড দিয়ে রেজিস্ট্রেশন করেলেই ৩০০ টাকা বোনাস!❤️🇧🇩\n\n"
    "💸টাকা বিকাশ/নগদ বা অন্য যে কোন মাধ্যমে নিতে পারবেন\n\n"
    "👌শর্ত :-বোনাস পেতে একাউন্ট ফুল ভেরিফাই করতে হবে!!✅\n\n"
    "🔄নিচে sign up বাটনে ক্লিক করে, Sign up করূন👇"
)


def load_config() -> dict:
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, dict):
                    return data
        except Exception:
            pass
    return {"photo": None, "caption": DEFAULT_CAPTION}


def save_config(data: dict) -> None:
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def build_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("Sign up", web_app=WebAppInfo(url=REF_URL))],
        [InlineKeyboardButton("Play Now", web_app=WebAppInfo(url=REF_URL))],
    ])


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not update.message:
        return
    cfg = load_config()
    caption = cfg.get("caption") or DEFAULT_CAPTION
    keyboard = build_keyboard()
    photo = cfg.get("photo")

    if photo:
        await update.message.reply_photo(
            photo=photo,
            caption=caption,
            parse_mode="HTML",
            reply_markup=keyboard,
        )
        return

    if os.path.exists("banner.jpg"):
        with open("banner.jpg", "rb") as img:
            await update.message.reply_photo(
                photo=img,
                caption=caption,
                parse_mode="HTML",
                reply_markup=keyboard,
            )
        return

    if os.path.exists(DEFAULT_BANNER):
        with open(DEFAULT_BANNER, "rb") as img:
            await update.message.reply_photo(
                photo=img,
                caption=caption,
                parse_mode="HTML",
                reply_markup=keyboard,
            )
        return

    await update.message.reply_text(
        text=caption,
        parse_mode="HTML",
        reply_markup=keyboard,
    )


async def set_image(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    msg = update.message
    if not msg or not msg.from_user or msg.from_user.id != ADMIN_ID:
        return

    target = msg.reply_to_message
    if not target or not target.photo:
        await msg.reply_text("একটি ব্যানার ছবির রিপ্লাইয়ে /setimage লিখুন।")
        return

    file_id = target.photo[-1].file_id
    cfg = load_config()
    cfg["photo"] = file_id
    save_config(cfg)
    await msg.reply_text("✅ ছবি সেভ হয়েছে!")


async def set_caption(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    msg = update.message
    if not msg or not msg.from_user or msg.from_user.id != ADMIN_ID:
        return

    text = " ".join(context.args).strip() if context.args else ""
    if not text:
        await msg.reply_text("ব্যবহার: /setcaption আপনার নতুন লেখা")
        return

    cfg = load_config()
    cfg["caption"] = text
    save_config(cfg)
    await msg.reply_text("✅ ক্যাপশন সেভ হয়েছে!")


async def fallback_text(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.message:
        await start(update, context)


def main() -> None:
    if not BOT_TOKEN:
        raise RuntimeError("BOT_TOKEN environment variable is missing.")
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("setimage", set_image))
    app.add_handler(CommandHandler("setcaption", set_caption))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, fallback_text))
    app.run_polling(drop_pending_updates=True)


if __name__ == "__main__":
    main()
