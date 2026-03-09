@echo off
title MT5 Trading Dashboard - Launcher
echo.
echo  ╔══════════════════════════════════════════════╗
echo  ║     MT5 TRADING DASHBOARD - QUICK START      ║
echo  ╚══════════════════════════════════════════════╝
echo.

:: ── CHECK PYTHON ──
where py >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python non trovato! Installa Python da https://python.org
    pause
    exit /b 1
)

:: ── CHECK NODE ──
where node >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Node.js non trovato! Installa Node da https://nodejs.org
    pause
    exit /b 1
)

:: ── SETUP .ENV ──
if not exist .env (
    echo [!] File .env non trovato. Creo da .env.example...
    copy .env.example .env
    echo [!] IMPORTANTE: Modifica il file .env con il tuo TELEGRAM_TOKEN!
    echo.
    notepad .env
    pause
)

:: ── 1. INSTALL PYTHON DEPS ──
echo [1/5] Installazione dipendenze Python...
py -m pip install -r requirements.txt -q

:: ── 2. INSTALL FRONTEND DEPS ──
echo [2/5] Installazione dipendenze Frontend...
cd frontend
if not exist node_modules (
    call npm install
) else (
    echo      Dipendenze gia installate, skip.
)
cd ..

:: ── 3. START FLASK API ──
echo [3/5] Avvio Web API (Flask)...
start "MT5 Web API" py api.py

:: ── 4. START FRONTEND ──
echo [4/5] Avvio Frontend (Vite)...
start "MT5 Frontend" cmd /c "cd frontend && npm run dev"

:: ── 5. START TELEGRAM BOT ──
echo [5/5] Avvio Bot Telegram...
start "MT5 Telegram Bot" py main.py

echo.
echo  ╔══════════════════════════════════════════════╗
echo  ║            TUTTO AVVIATO!                    ║
echo  ║                                              ║
echo  ║  Dashboard:  http://localhost:3000            ║
echo  ║  API:        http://localhost:5000            ║
echo  ║  Bot:        attivo su Telegram               ║
echo  ╚══════════════════════════════════════════════╝
echo.
echo  Hai 3 finestre aperte: API, Frontend, Bot
echo  Chiudi questa finestra quando vuoi.
pause