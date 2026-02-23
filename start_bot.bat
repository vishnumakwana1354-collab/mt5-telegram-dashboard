@echo off
title Bot Vantage Team
echo =========================================
echo    Avvio del Bot Telegram del Team...
echo =========================================
echo.
echo Controllo moduli mancanti (se necessario)...
py -m pip install -r requirements.txt -q
echo.
echo Avvio di bot.py...
py main.py
pause