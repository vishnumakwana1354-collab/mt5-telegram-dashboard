import telebot
from telebot import types
import MetaTrader5 as mt5
import os
from dotenv import load_dotenv
from datetime import datetime # <-- NUOVA IMPORTAZIONE PER L'ORARIO

# Carica le variabili
load_dotenv()
TOKEN = os.getenv('TELEGRAM_TOKEN')

bot = telebot.TeleBot(TOKEN)

def crea_tastiera():
    markup = types.InlineKeyboardMarkup()
    btn_saldo = types.InlineKeyboardButton("📊 Aggiorna Saldo", callback_data="cmd_saldo")
    btn_posizioni = types.InlineKeyboardButton("📈 Posizioni Aperte", callback_data="cmd_posizioni")
    markup.add(btn_saldo)
    markup.add(btn_posizioni)
    return markup

@bot.message_handler(commands=['start', 'menu'])
def messaggio_benvenuto(message):
    testo = "👋 Ciao! Sono il Bot del Team Vantage.\nScegli un'opzione qui sotto:"
    bot.reply_to(message, testo, reply_markup=crea_tastiera())

@bot.callback_query_handler(func=lambda call: True)
def gestione_bottoni(call):
    bot.answer_callback_query(call.id)
    
    if call.data == "cmd_saldo":
        if not mt5.initialize():
            bot.send_message(call.message.chat.id, "⚠️ Errore: MT5 non connesso.")
            return
            
        conto = mt5.account_info()
        if conto is not None:
            # Calcoliamo l'ora esatta in questo momento
            ora_attuale = datetime.now().strftime("%H:%M:%S")
            
            testo = (
                "📊 *SITUAZIONE CONTO* 📊\n\n"
                f"👤 Conto: {conto.name}\n"
                f"💰 Saldo: {conto.balance} {conto.currency}\n"
                f"📈 Equity: {conto.equity} {conto.currency}\n"
                f"🆓 Margine Libero: {conto.margin_free}\n\n"
                f"🔄 _Ultimo aggiornamento: {ora_attuale}_" # <-- Il testo cambia sempre!
            )
            
            # TRY/EXCEPT: Proviamo ad aggiornare il messaggio
            try:
                bot.edit_message_text(
                    chat_id=call.message.chat.id,
                    message_id=call.message.message_id,
                    text=testo,
                    reply_markup=crea_tastiera(),
                    parse_mode="Markdown"
                )
            except telebot.apihelper.ApiTelegramException as e:
                # Se Telegram si lamenta che il messaggio è identico, lo ignoriamo in silenzio
                if "message is not modified" in str(e):
                    pass
                else:
                    print(f"Errore Telegram inaspettato: {e}")
        else:
            bot.send_message(call.message.chat.id, "⚠️ Impossibile leggere i dati da MT5.")
            
    elif call.data == "cmd_posizioni":
        ora_attuale = datetime.now().strftime("%H:%M:%S")
        testo = f"🚧 *Lavori in corso!* 🚧\nLa funzione trade arriverà a breve!\n\n🔄 _Ultimo click: {ora_attuale}_"
        try:
            bot.edit_message_text(
                chat_id=call.message.chat.id,
                message_id=call.message.message_id,
                text=testo,
                reply_markup=crea_tastiera(),
                parse_mode="Markdown"
            )
        except Exception:
            pass

print("Bot avviato! (Premi CTRL+C per spegnerlo)")
bot.infinity_polling()