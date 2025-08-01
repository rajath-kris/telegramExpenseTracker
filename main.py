# main.py

from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, ContextTypes, filters

from sheets_logger import log_to_google_sheet, parse_message, VALID_CATEGORIES

# BOT CONFIG
TOKEN = '8306223323:AAE2r2vOx4634dl1DDpzpwVvYSXWoWecOz0'
BOT_USERNAME = '@Bombaclaart_bot'

# COMMANDS
async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Wagwan g, start logging your expenses now!")

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Bombaclaart, just type : description amount category\n \u2728 Example: Prime 15 Groceries")

async def custom_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("This is a custom command!")

# RESPONSE ENGINE

def handle_response(text: str) -> str:
    processed = text.lower()
    if "hello" in processed:
        return "Wagwann broski"
    if "how are you" in processed:
        return "doing bless you know"
    return "Bombaclaat what you saying my g"

# MESSAGE HANDLER

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    message_type = update.message.chat.type
    text = update.message.text
    print(f"User ({update.message.chat.id}) in {message_type} : {text}")

    if message_type == "group" and BOT_USERNAME in text:
        new_text = text.replace(BOT_USERNAME, '').strip()
    elif message_type == "private":
        new_text = text
    else:
        return

    response = handle_response(new_text)
    desc, amount, category = parse_message(new_text)

    if desc is not None:
        log_to_google_sheet(desc, amount, category)
        await update.message.reply_text(f"\u2705 Logged: {desc}, ${amount} under {category}")
    else:
        await update.message.reply_text("\u274C Couldn't log that. Use format:\n\ud83d\udc49 description amount category\nExample: Subway 10 food")

# ERROR HANDLER

async def error(update: Update, context: ContextTypes.DEFAULT_TYPE):
    print(f"Update: {update} caused error {context.error}")

# APP STARTUP

if __name__ == '__main__':
    print("Starting bot...")
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler('start', start_command))
    app.add_handler(CommandHandler('help', help_command))
    app.add_handler(CommandHandler('custom', custom_command))
    app.add_handler(MessageHandler(filters.TEXT, handle_message))
    app.add_error_handler(error)
    print("Polling...")
    app.run_polling(poll_interval=3)
