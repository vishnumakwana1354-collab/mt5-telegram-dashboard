<div align="center">

# 📊 MT5 Telegram Dashboard

**A real-time MetaTrader 5 trading dashboard with Telegram Bot integration.**

Monitor your trades, view interactive candlestick charts, and track your P/L — from your browser or directly inside Telegram as a Mini App.

[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)](https://python.org)
[![Vue.js](https://img.shields.io/badge/Vue.js-3-4FC08D?logo=vue.js&logoColor=white)](https://vuejs.org)
[![MetaTrader 5](https://img.shields.io/badge/MetaTrader-5-blue)](https://www.metatrader5.com)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

![Preview](docs/preview.png)

</div>

---

## ✨ Features

🔹 **Live Candlestick Chart** — Interactive TradingView chart with 7 symbols and 7 timeframes  
🔹 **Account Overview** — Balance, Equity, Free Margin, Floating P/L (net of swap & commission)  
🔹 **Open Positions** — Real-time table with swap, commission, net profit & totals row  
🔹 **Realized P/L** — Filter profits by Today / Week / Month / Custom date range  
🔹 **Trade History** — Browse closed deals with full details  
🔹 **Telegram Bot** — Quick balance & positions check via inline buttons  
🔹 **Telegram Mini App** — Full dashboard inside Telegram chat  
🔹 **Auto-Refresh** — Chart and data update automatically every 5–10 seconds  
🔹 **Dark Theme** — Professional trading terminal design  
🔹 **Mock Data** — Works without MT5 for UI preview  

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
| Web API | Flask + Flask-CORS | `:5000` |
| Frontend | Vue 3 + Vite + Lightweight Charts | `:3000` |
| Telegram Bot | pyTelegramBotAPI | — |

---

## 🚀 Quick Start

### Prerequisites

| Requirement | Version | Link |
|-------------|---------|------|
| Windows | 10/11 | Required for MT5 |
| MetaTrader 5 | Latest | [Download](https://www.metatrader5.com/en/download) |
| Python | 3.10+ | [Download](https://www.python.org/downloads/) |
| Node.js | 18+ | [Download](https://nodejs.org/) |

### Installation

```bash
# 1. Clone the repo
git clone https://github.com/YOUR_USERNAME/mt5-telegram-dashboard.git
cd mt5-telegram-dashboard

# 2. Create your config file
copy .env.example .env
```

Edit `.env` with your values:

```env
TELEGRAM_TOKEN=your_telegram_bot_token_here
WEBAPP_URL=https://your-domain.ngrok-free.dev
```

> 💡 **Get a Telegram Token:** Message [@BotFather](https://t.me/BotFather) → `/newbot` → follow the steps.

### Option A: One-Click Start (Windows)

Simply double-click **`start_bot.bat`** — it handles everything automatically:
- ✅ Checks Python & Node.js are installed
- ✅ Creates `.env` if missing
- ✅ Installs all dependencies
- ✅ Starts API, Frontend, and Bot

### Option B: Manual Start

Open **3 separate terminals:**

```bash
# Terminal 1 — Backend API
pip install -r requirements.txt
python api.py
```
```bash
# Terminal 2 — Frontend
cd frontend
npm install
npm run dev
```
```bash
# Terminal 3 — Telegram Bot
python main.py
```

### 🎉 Open the Dashboard

**→ [http://localhost:3000](http://localhost:3000)**

> The dashboard also works **without MT5 running** — it will show realistic mock data so you can preview the UI.

---

## 📱 Telegram Mini App Setup

To use the dashboard as a Telegram Mini App (opens inside the Telegram chat):

**1.** Expose your frontend over HTTPS using [ngrok](https://ngrok.com/):
```bash
ngrok http 3000
```

**2.** Copy the `https://` URL into your `.env`:
```env
WEBAPP_URL=https://abc123.ngrok-free.dev
```

**3.** Set the Menu Button via [@BotFather](https://t.me/BotFather):  
`/mybots` → select your bot → **Bot Settings** → **Menu Button** → paste your URL

**4.** Restart `npm run dev` and `python main.py`

**5.** Open the bot chat on Telegram — tap the **Menu Button** or the **📱 Trading Dashboard** button.

> ⚠️ Telegram requires **HTTPS**. For production, deploy to [Vercel](https://vercel.com), [Netlify](https://netlify.com), or a VPS with SSL.

---

## 📡 API Reference

| Method | Endpoint | Description | Parameters |
|--------|----------|-------------|------------|
| `GET` | `/api/balance` | Account info | — |
| `GET` | `/api/positions` | Open positions | — |
| `GET` | `/api/history` | Closed trades | `days` (default: 30) |
| `GET` | `/api/candles` | Candlestick data | `symbol`, `timeframe`, `count` |

**Example:**
```
GET /api/candles?symbol=EURUSD&timeframe=H1&count=500
```

---

## 📁 Project Structure

```
mt5-telegram-dashboard/
│
├── api.py                # Flask REST API server
├── mt5_engine.py         # MetaTrader 5 data layer
├── main.py               # Telegram bot
├── start_bot.bat         # One-click Windows launcher
├── requirements.txt      # Python dependencies
├── .env.example          # Environment template
├── LICENSE               # MIT License
│
├── frontend/             # Vue.js Web Application
│   ├── index.html
│   ├── package.json
│   ├── vite.config.js    # Auto-reads WEBAPP_URL from .env
│   └── src/
│       ├── main.js
│       ├── App.vue                # Layout + dark theme
│       ├── assets/
│       │   └── logo.jpg           # Custom logo
│       └── components/
│           ├── TradingChart.vue   # Candlestick chart
│           └── Dashboard.vue      # Stats, P/L filter, tables
│
├── tests/
│   └── test_mt5.py       # MT5 connection test
│
└── docs/
    └── preview.png        # README screenshot
```

---

## 🛠️ Built With

- **[MetaTrader5](https://pypi.org/project/MetaTrader5/)** — Trading platform API
- **[Flask](https://flask.palletsprojects.com/)** — Lightweight Python web framework
- **[pyTelegramBotAPI](https://github.com/eternnoir/pyTelegramBotAPI)** — Telegram Bot API wrapper
- **[Vue 3](https://vuejs.org/)** — Frontend framework
- **[Vite](https://vitejs.dev/)** — Build tool
- **[Lightweight Charts](https://github.com/nicolomaioli/lightweight-charts-python)** — TradingView charting library
- **[Axios](https://axios-http.com/)** — HTTP client

---

## 🤝 Contributing

Contributions are welcome! Feel free to open issues or submit pull requests.

---

## 📝 License

This project is licensed under the **MIT License** — see the [LICENSE](LICENSE) file for details.
