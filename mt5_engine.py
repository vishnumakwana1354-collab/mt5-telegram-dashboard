import MetaTrader5 as mt5

def init_mt5():
    """Initialize connection to MetaTrader 5 in the background."""
    if not mt5.initialize():
        print(f"⚠️ MT5 Error: Initialization failed. Code: {mt5.last_error()}")
        return False
    return True

def get_account_info():
    """Return account balance and details as a dictionary."""
    if not init_mt5():
        return None
        
    account = mt5.account_info()
    if account is None:
        return None
        
    # Convert the MT5 object into a clean Python dictionary
    return {
        "name": account.name,
        "server": account.server,
        "balance": account.balance,
        "equity": account.equity,
        "margin_free": account.margin_free,
        "currency": account.currency
    }

def get_open_positions():
    """Return a list of all currently open positions."""
    if not init_mt5():
        return []
        
    positions = mt5.positions_get()
    
    # Return an empty list if there are no open positions
    if positions is None or len(positions) == 0:
        return []
        
    trades = []
    for pos in positions:
        # Convert order type (0 = BUY, 1 = SELL)
        order_type = "BUY" if pos.type == mt5.POSITION_TYPE_BUY else "SELL"
        
        trades.append({
            "ticket": pos.ticket,
            "symbol": pos.symbol,
            "type": order_type,
            "volume": pos.volume,
            "price_open": pos.price_open,
            "price_current": pos.price_current,
            "sl": pos.sl,
            "tp": pos.tp,
            "profit": pos.profit,
            "time": pos.time # Timestamp of when the trade was opened
        })
        
    return trades