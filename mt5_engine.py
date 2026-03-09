import MetaTrader5 as mt5
from datetime import datetime, timedelta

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
        
        # Note: positions have 'swap' but may not have 'commission' (commission is on deals)
        swap = getattr(pos, 'swap', 0) or 0
        commission = getattr(pos, 'commission', 0) or 0
        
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
            "swap": swap,
            "commission": commission,
            "net_profit": round(pos.profit + swap + commission, 2),
            "time": pos.time # Timestamp of when the trade was opened
        })
        
    return trades

def get_trade_history(days=30):
    """Return a list of closed deals from the last N days."""
    if not init_mt5():
        return []

    date_from = datetime.now() - timedelta(days=days)
    date_to = datetime.now()

    deals = mt5.history_deals_get(date_from, date_to)

    if deals is None or len(deals) == 0:
        return []

    history = []
    for deal in deals:
        # Filter only actual trades (entry/exit), skip balance operations
        if deal.type > 1:
            continue

        order_type = "BUY" if deal.type == 0 else "SELL"

        history.append({
            "ticket": deal.ticket,
            "order": deal.order,
            "symbol": deal.symbol,
            "type": order_type,
            "volume": deal.volume,
            "price": deal.price,
            "profit": deal.profit,
            "commission": deal.commission,
            "swap": deal.swap,
            "net_profit": round(deal.profit + deal.swap + deal.commission, 2),
            "time": deal.time
        })

    return history

# Mapping of timeframe strings to MT5 constants
TIMEFRAMES = {
    "M1": mt5.TIMEFRAME_M1,
    "M5": mt5.TIMEFRAME_M5,
    "M15": mt5.TIMEFRAME_M15,
    "M30": mt5.TIMEFRAME_M30,
    "H1": mt5.TIMEFRAME_H1,
    "H4": mt5.TIMEFRAME_H4,
    "D1": mt5.TIMEFRAME_D1,
    "W1": mt5.TIMEFRAME_W1,
}

def get_candles(symbol="EURUSD", timeframe="H1", count=500):
    """Return OHLCV candlestick data for charting."""
    if not init_mt5():
        return []

    tf = TIMEFRAMES.get(timeframe, mt5.TIMEFRAME_H1)
    rates = mt5.copy_rates_from_pos(symbol, tf, 0, count)

    if rates is None or len(rates) == 0:
        return []

    candles = []
    for r in rates:
        candles.append({
            "time": int(r['time']),
            "open": float(r['open']),
            "high": float(r['high']),
            "low": float(r['low']),
            "close": float(r['close']),
            "volume": int(r['real_volume']) if 'real_volume' in r.dtype.names else int(r['tick_volume'])
        })

    return candles