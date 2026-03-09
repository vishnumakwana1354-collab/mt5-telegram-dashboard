# 📊 MT5 Trading Dashboard

A **MetaTrader 5 Trading Dashboard** with a Telegram Bot and a real-time Web App.  
Monitor your trades, view candlestick charts, and track P/L — all from your browser or directly inside Telegram.

![Preview](docs/preview.png)

---

## ✨ Features

- **📈 Live Candlestick Chart** — Interactive chart (TradingView Lightweight Charts) with symbol & timeframe selectors
- **💰 Account Overview** — Balance, Equity, Free Margin, Floating P/L (net of swap & commission)
- **📋 Positions Table** — Open positions with swap, commission, and net profit details
- **📊 Realized P/L** — Filter by Today / Week / Month / Custom date range
- **📜 Trade History** — Closed deals with full details
- **🤖 Telegram Bot** — Quick access to balance & positions from Telegram
- **📱 Telegram Mini App** — Open the full dashboard directly inside Telegram
- **🌙 Dark Theme** — Professional trading terminal design
- **🔄 Auto-Refresh** — Data updates every 5–10 seconds

---

## 🏗️ Architecture

```
┌─────────────────┐     ┌──────────────┐     ┌──────────────┐
│   MetaTrader 5  │◄───►│  Flask API   │◄───►│  Vue.js App  │
│   (Terminal)    │     │  (api.py)    │     │  (frontend/) │
└─────────────────┘     └──────┬───────┘     └──────────────┘
                               │
                        ┌──────┴───────┐
                        │ Telegram Bot │
                        │  (main.py)   │
                        └──────────────┘
```

| Component | Tech | Port |
|-----------|------|------|
| MT5 Engine | `MetaTrader5` Python API | — |
| Web API | Flask + Flask-CORS | `5000` |
| Frontend | Vue 3 + Vite + Lightweight Charts | `3000` |
| Bot | pyTelegramBotAPI | — |

---

## 🚀 Quick Start

### Prerequisites

- **Windows** (required for MetaTrader 5)
- **MetaTrader 5** installed and logged in
- **Python 3.10+** — [Download](https://www.python.org/downloads/)
- **Node.js 18+** — [Download](https://nodejs.org/)

### 1. Clone the repo

```bash
git clone https://github.com/YOUR_USERNAME/mt5-bot.git
cd mt5-bot
```

### 2. Configure environment

```bash
copy .env.example .env
```

Edit `.env` with your values:

```env
TELEGRAM_TOKEN=your_telegram_bot_token
WEBAPP_URL=https://your-ngrok-url.ngrok-free.dev
```

> **How to get a Telegram Token:** Message [@BotFather](https://t.me/BotFather) on Telegram → `/newbot` → follow the steps.

### 3. One-Click Start (Windows)

Double-click **`start_bot.bat`** — it will install all dependencies and start everything automatically.

### 3b. Manual Start

If you prefer to start manually, open **3 terminals**:

```bash
# Terminal 1 — Install & start the API
pip install -r requirements.txt
python api.py

# Terminal 2 — Install & start the frontend
cd frontend
npm install
npm run dev

# Terminal 3 — Start the Telegram bot
python main.py
```

### 4. Open the Dashboard

🌐 **http://localhost:3000**

---

## 📱 Telegram Web App Setup

To open the dashboard directly inside Telegram:

1. **Expose your frontend with ngrok:**
   ```bash
   ngrok http 3000
   ```
   Copy the `https://` URL.

2. **Add it to `.env`:**
   ```env
   WEBAPP_URL=https://your-url.ngrok-free.dev
   ```

3. **Set Menu Button in BotFather:**  
   Open [@BotFather](https://t.me/BotFather) → `/mybots` → your bot → **Bot Settings** → **Menu Button** → paste the ngrok URL.

4. **Restart** `npm run dev` and `python main.py`.

5. Open the chat with your bot on Telegram — the **Menu Button** and **📱 Trading Dashboard** button will open the web app.

> ⚠️ Telegram requires **HTTPS**. For production, deploy the frontend to a service like Vercel, Netlify, or a VPS with SSL.

---

## 📡 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/balance` | Account balance & info |
| `GET` | `/api/positions` | Open positions |
| `GET` | `/api/history?days=30` | Closed trade history |
| `GET` | `/api/candles?symbol=EURUSD&timeframe=H1&count=500` | Candlestick data |

---

## 📁 Project Structure

```
mt5-bot/
├── api.py              # Flask REST API
├── mt5_engine.py        # MetaTrader 5 connection & data
├── main.py              # Telegram bot
├── start_bot.bat        # One-click launcher (Windows)
├── requirements.txt     # Python dependencies
├── .env.example         # Environment variables template
│
├── frontend/            # Vue.js Web App
│   ├── index.html
│   ├── package.json
│   ├── vite.config.js
│   └── src/
│       ├── main.js
│       ├── App.vue           # Root layout & dark theme
│       └── components/
│           ├── TradingChart.vue  # Candlestick chart
│           └── Dashboard.vue     # Stats, P/L filter, tables
│
└── tests/
    └── test_mt5.py      # MT5 connection test
```

---

## 🛠️ Tech Stack

- **Backend:** Python, Flask, MetaTrader5, pyTelegramBotAPI
- **Frontend:** Vue 3, Vite, Lightweight Charts (TradingView), Axios
- **Design:** Dark theme, glassmorphism, Inter + JetBrains Mono fonts

---

## 📝 License

This project is open source and available under the [MIT License](LICENSE).
