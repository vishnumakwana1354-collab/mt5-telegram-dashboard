import telebot
from telebot import types
import os
from dotenv import load_dotenv
from datetime import datetime

# Import our custom MT5 engine
import mt5_engine

# Load environment variables
load_dotenv()
TOKEN = os.getenv('TELEGRAM_TOKEN')
WEBAPP_URL = os.getenv('WEBAPP_URL', '')  # e.g. https://your-domain.com

# Initialize the bot
bot = telebot.TeleBot(TOKEN)

def create_keyboard():
    """Create the inline keyboard with action buttons."""
    markup = types.InlineKeyboardMarkup()
    btn_balance = types.InlineKeyboardButton("📊 Balance", callback_data="cmd_balance")
    btn_positions = types.InlineKeyboardButton("📈 Open Positions", callback_data="cmd_positions")
    
    markup.add(btn_balance)
    markup.add(btn_positions)
    
    # Add WebApp button if URL is configured
    if WEBAPP_URL:
        btn_webapp = types.InlineKeyboardButton(
            "📱 Trading Dashboard",
            web_app=types.WebAppInfo(url=WEBAPP_URL)
        )
        markup.add(btn_webapp)
    
    return markup

@bot.message_handler(commands=['start', 'menu'])
def welcome_message(message):
    """Handle the /start command and show the main menu."""
    text = "👋 Hello! I'm the Vantage Team Bot.\nChoose an option below:"
    bot.reply_to(message, text, reply_markup=create_keyboard())

@bot.callback_query_handler(func=lambda call: True)
def handle_buttons(call):
    """Handle clicks on the inline keyboard."""
    # Acknowledge the callback to remove the loading animation on the button
    bot.answer_callback_query(call.id)
    
    current_time = datetime.now().strftime("%H:%M:%S")
    
    # --- BALANCE BUTTON ---
    if call.data == "cmd_balance":
        account = mt5_engine.get_account_info()
        
        if account:
            text = (
                "📊 *ACCOUNT STATUS* 📊\n\n"
                f"👤 Account: {account['name']}\n"
                f"💰 Balance: {account['balance']} {account['currency']}\n"
                f"📈 Equity: {account['equity']} {account['currency']}\n"
                f"🆓 Free Margin: {account['margin_free']}\n\n"
                f"🔄 _Last updated: {current_time}_"
            )
        else:
            text = f"⚠️ *Error:* Cannot retrieve data from MT5.\n\n🔄 _Last updated: {current_time}_"
            
        update_message(call, text)
            
    # --- OPEN POSITIONS BUTTON ---
    elif call.data == "cmd_positions":
        trades = mt5_engine.get_open_positions()
        
        if not trades:
            text = f"💤 *No open positions at the moment.*\n\n🔄 _Last updated: {current_time}_"
        else:
            text = f"📈 *OPEN POSITIONS* ({len(trades)})\n\n"
            for t in trades:
                # Determine emoji based on profit
                profit_emoji = "🟢" if t['profit'] > 0 else "🔴"
                
                text += (
                    f"*{t['symbol']}* | {t['type']} | Vol: {t['volume']}\n"
                    f"Price: {t['price_open']} ➡️ {t['price_current']}\n"
                    f"Profit: {profit_emoji} *{t['profit']}*\n"
                    "----------\n"
                )
            text += f"\n🔄 _Last updated: {current_time}_"
            
        update_message(call, text)

def update_message(call, text):
    """Helper function to update the message text safely."""
    try:
        bot.edit_message_text(
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            text=text,
            reply_markup=create_keyboard(),
            parse_mode="Markdown"
        )
    except telebot.apihelper.ApiTelegramException as e:
        # Ignore the "message is not modified" error
        if "message is not modified" not in str(e):
            print(f"Unexpected Telegram Error: {e}")

if __name__ == "__main__":
    print("Bot is running! (Press CTRL+C to stop)")
    bot.infinity_polling()