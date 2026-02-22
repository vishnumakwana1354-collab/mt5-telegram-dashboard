import telebot
import MetaTrader5 as mt5
import os
from dotenv import load_dotenv

load_dotenv()

TOKEN = os.getenv('TELEGRAM_TOKEN')

# Inizializzo il bot
bot = telebot.TeleBot(TOKEN)

# Comando /start (messaggio di benvenuto)
@bot.message_handler(commands=['start'])
def benvenuto(message):
    bot.reply_to(message, "Ciao! Sono il bot di monitoraggio del team. 📈\nScrivi /saldo per vedere la situazione del conto in tempo reale.")

# Comando /saldo (interroga MT5)
@bot.message_handler(commands=['saldo'])
def invia_saldo(message):
    # 1. Mi assicuro che MT5 sia connesso
    if not mt5.initialize():
        bot.reply_to(message, "⚠️ Errore: Impossibile comunicare con MetaTrader 5 sul server.")
        return
    
    # 2. Estraggo i dati del conto
    conto = mt5.account_info()
    
    if conto is not None:
        # 3. Formatto il messaggio con un po' di emoji per renderlo carino
        testo = (
            "📊 SITUAZIONE CONTO 📊\n\n"
            f"👤 Conto: {conto.name}\n"
            f"🏦 Server: {conto.server}\n"
            f"💰 Saldo: {conto.balance} {conto.currency}\n"
            f"📈 Equity: {conto.equity} {conto.currency}\n"
            f"🆓 Margine Libero: {conto.margin_free}"
        )
        bot.reply_to(message, testo)
    else:
        bot.reply_to(message, "⚠️ MT5 è aperto ma non riesco a leggere i dati. Controlla il login.")

print("Bot avviato e in ascolto... (Premi CTRL+C per spegnerlo)")
# Questa funzione tiene il bot acceso all'infinito per leggere i messaggi
bot.infinity_polling()
