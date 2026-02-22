import MetaTrader5 as mt5

# 1. Inizializza la connessione con il terminale MT5 aperto in background
print("Tentativo di connessione a MT5...")
if not mt5.initialize():
    print("Inizializzazione fallita. Codice errore:", mt5.last_error())
    quit()

# 2. Estrai le informazioni del conto corrente
account_info = mt5.account_info()

if account_info is not None:
    print("\n--- CONNESSIONE RIUSCITA ---")
    print(f"Broker Server: {account_info.server}")
    print(f"Login ID: {account_info.login}")
    print(f"Saldo (Balance): {account_info.balance} {account_info.currency}")
    print(f"Controvalore (Equity): {account_info.equity} {account_info.currency}")
    print(f"Margine Libero: {account_info.margin_free}")
    print("----------------------------\n")
else:
    print("Connessione a MT5 riuscita, ma impossibile leggere i dati del conto. Controlla di aver fatto il login su MT5.")

# 3. Chiudi la connessione
mt5.shutdown()
