from typing import Final

from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

import gspread
from oauth2client.service_account import ServiceAccountCredentials

from gspread_formatting import set_column_width, format_cell_range, CellFormat, TextFormat, Color, NumberFormat
import gspread_formatting as gsf

from datetime import datetime


import pandas as pd
from openpyxl.styles import Font, Alignment, PatternFill


# BOT CONFIG
TOKEN: Final = '8306223323:AAE2r2vOx4634dl1DDpzpwVvYSXWoWecOz0'
BOT_USERNAME: Final = '@Bombaclaart_bot'

# CATEGORIES
VALID_CATEGORIES = ['food', 'groceries', 'entertainment', 'transport', 'income', 'other']

# COMMANDS

async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Wagwan g, start logging your expenses now!")

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Bombaclaart, just type : description amount category\n 👉Example: Prime 15 Groceries")

async def custom_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("This is a custom command!")


def parse_message(text: str):
    parts = text.strip().split()

    try:
        amount = float(parts[-2])
        category = parts[-1].lower()

        if category not in VALID_CATEGORIES:
            return None, None, None

        description = " ".join(parts[:-2])
        return description, amount, category.capitalize()

    except:
        return None, None, None
    
# GOOGLE SHEET LOGGING FUNCTION 

def log_to_google_sheet(description: str, amount: float, category: str):
    # Setup credentials
    scope = ["https://spreadsheets.google.com/feeds",
             "https://www.googleapis.com/auth/drive"]
    
    creds = ServiceAccountCredentials.from_json_keyfile_name("credentials.json", scope)
    client = gspread.authorize(creds)

    # Open the master Google Sheet
    sheet_file = client.open("Expenses Bot Log")

    # Get current month name (e.g., 'July')
    month_name = datetime.today().strftime('%B')

    # Try to get the month's worksheet (tab), else create it
    try:
        worksheet = sheet_file.worksheet(month_name)
    except gspread.exceptions.WorksheetNotFound:
        worksheet = create_formatted_worksheet(sheet_file, month_name)
        # worksheet = sheet_file.add_worksheet(title=month_name, rows="1000", cols="4")
        # worksheet.append_row(["Date", "Description", "Amount", "Category"])

    date = datetime.today().strftime('%Y-%m-%d')
    row = [date, description, str(amount), category]

    # Append row to sheet
    worksheet.append_row(row)

# == FORMATTED HEADER ==

def create_formatted_worksheet(sheet_file, title):

    worksheet = sheet_file.add_worksheet(title=title, rows="1000", cols="4")
    worksheet.append_row(["Date", "Description", "Amount", "Category"])

    # Apply formatting using gspread_formatting
    header_format = CellFormat(
        textFormat=TextFormat(bold=True, fontSize= 20),
        horizontalAlignment='CENTER',
        backgroundColor=Color(0.85, 0.92, 0.98)  # light blue
    )

    currency_format = CellFormat(numberFormat=NumberFormat(type='Currency', pattern = '$#,##0.00'))

    logging_format = CellFormat(
        textFormat=TextFormat(fontSize=11   ),
        horizontalAlignment='CENTER'
    )

    date_format = CellFormat(numberFormat=NumberFormat(type='Date', pattern='mmmm dd, yyyy'))
    # Apply header formatting to A1:D1
    gsf.format_cell_range(worksheet, 'A1:D1', header_format)

    # Apply currency formatting to C column

    gsf.format_cell_range(worksheet, 'A2:C1000', currency_format)

    gsf.format_cell_range(worksheet, 'A2:D1000', logging_format)
    
    gsf.format_cell_range(worksheet, 'A2:A1000', date_format)


    # Set column widths
    set_column_width(worksheet, 'A', 150)
    set_column_width(worksheet, 'B', 200)
    set_column_width(worksheet, 'C', 150)
    set_column_width(worksheet, 'D', 150)

    return worksheet

# EXCEL LOGGING FUNCTION
def log_to_excel(description: str, amount: float, category: str):
    file_name = "expenses.xlsx"
    date = datetime.today().strftime('%Y-%m-%d')

    try:
        df = pd.read_excel(file_name, engine='openpyxl')
    except Exception as e:
        print("Excel read error:", e)
        df = pd.DataFrame(columns=["Date", "Description", "Amount", "Category"])

    new_row = pd.DataFrame([[date, description, amount, category]],
                           columns=["Date", "Description", "Amount", "Category"])

    df = pd.concat([df, new_row], ignore_index=True)
    df.to_excel(file_name, index=False,engine='openpyxl')


# Responses

def handle_response(text: str) -> str:
    processed:str = text.lower()

    if "hello" in processed:
        return "Wagwann broski"
    
    if "how are you" in processed:
        return "doing bless you know"
    
    return "Bombaclaat what you saying my g"

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    message_type: str = update.message.chat.type # Is this a group chat or private message?
    text:str = update.message.text

    print(f"User ({update.message.chat.id}) in {message_type} : {text}")

    if message_type == "group":
        if BOT_USERNAME in text:
            new_text:str = text.replace(BOT_USERNAME, '').strip()
            response:str = handle_response(new_text)
        else:
            return
    else:
        response:str = handle_response(text)
        new_text = text

    desc, amount, category = parse_message(new_text)

    if desc is not None:
        # log_to_excel(desc, samount, category)
        log_to_google_sheet(desc, amount, category)

        await update.message.reply_text(f"✅ Logged: {desc}, ${amount} under {category}")
    else:
        await update.message.reply_text("❌ Couldn't log that. Use format:\n👉 description amount category\nExample: Subway 10 food")

    # print("Bot: " , response)
    # await update.message.reply_text(response)

async def error(update: Update, context: ContextTypes.DEFAULT_TYPE):
    print(f"Update: {update} caused error {context.error}")


if __name__ == '__main__':
    print("Starting bot...")
    app = Application.builder().token(TOKEN).build()

    # Commands
    app.add_handler(CommandHandler('start', start_command))
    app.add_handler(CommandHandler('help', help_command))
    app.add_handler(CommandHandler('custom', custom_command))

    # Messages
    app.add_handler(MessageHandler(filters.TEXT, handle_message))

    # Errors

    app.add_error_handler(error)

    # Check constantly for updates and user messages using polling
    print("Polling...")
    app.run_polling(poll_interval=3)