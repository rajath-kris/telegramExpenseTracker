# sheets_logger.py

import gspread
from oauth2client.service_account import ServiceAccountCredentials
from datetime import datetime
from gspread_formatting import (
    format_cell_range, set_column_width,
    CellFormat, TextFormat, Color, NumberFormat
)

VALID_CATEGORIES = ['food', 'groceries', 'entertainment', 'transport', 'income', 'other']

# Message Parser

def parse_message(text):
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

# Formatting and crate sheet

def create_formatted_worksheet(sheet_file, title):
    worksheet = sheet_file.add_worksheet(title=title, rows="1000", cols="4")
    worksheet.append_row(["Date", "Description", "Amount", "Category"])

    # Header formatting
    header_format = CellFormat(
        textFormat=TextFormat(bold=True, fontSize=20),
        horizontalAlignment='CENTER',
        backgroundColor=Color(0.85, 0.92, 0.98)
    )
    format_cell_range(worksheet, 'A1:D1', header_format)

    # Set column widths
    set_column_width(worksheet, 'A', 150)
    set_column_width(worksheet, 'B', 200)
    set_column_width(worksheet, 'C', 150)
    set_column_width(worksheet, 'D', 150)

    # Currency formatting
    currency_format = CellFormat(
        numberFormat=NumberFormat(type='CURRENCY', pattern='$#,##0.00')
    )
    format_cell_range(worksheet, 'C2:C1000', currency_format)

    # Date formatting
    date_format = CellFormat(
        numberFormat=NumberFormat(type='DATE', pattern='mmmm dd, yyyy')
    )
    format_cell_range(worksheet, 'A2:A1000', date_format)

    # Uniform row formatting
    row_format = CellFormat(
        textFormat=TextFormat(fontSize=11),
        horizontalAlignment='CENTER'
    )
    format_cell_range(worksheet, 'A2:D1000', row_format)

    return worksheet

# Main logger

def log_to_google_sheet(description, amount, category):
    scope = [
        "https://spreadsheets.google.com/feeds",
        "https://www.googleapis.com/auth/drive"
    ]
    creds = ServiceAccountCredentials.from_json_keyfile_name("credentials.json", scope)
    client = gspread.authorize(creds)

    sheet_file = client.open("Expenses Bot Log")
    month_name = datetime.today().strftime('%B')

    try:
        worksheet = sheet_file.worksheet(month_name)
    except gspread.exceptions.WorksheetNotFound:
        worksheet = create_formatted_worksheet(sheet_file, month_name)

    date = datetime.today().strftime('%Y-%m-%d')
    now = datetime.now()

    date_serial = (now - datetime(1899, 12, 30)).days + now.hour / 24 + now.minute / 1440

    # row = [now.strftime('%Y-%m-%d'), description, float(amount), category]
    row = [date_serial, description, float(amount), category]

    worksheet.append_row(row)

    # Optionally: call summary updater here if needed
