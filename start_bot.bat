@echo off
title Launcher Vantage Team
echo ==================================================
echo    AVVIO SISTEMA COMPLETO (BOT + WEB API)
echo ==================================================
echo.

:: 1. Installiamo le dipendenze (silenziosamente)
echo [1/3] Controllo aggiornamenti librerie...
py -m pip install -r requirements.txt -q

:: 2. Avviamo il Server Web (Flask) in una nuova finestra
echo [2/3] Avvio del Server Web API (api.py)...
start "Vantage Web API" py api.py

:: 3. Avviamo il Bot Telegram in una nuova finestra
echo [3/3] Avvio del Bot Telegram (main.py)...
start "Vantage Telegram Bot" py main.py

echo.
echo TUTTO AVVIATO! 
echo Ora hai due finestre nere aperte:
echo 1. Quella del Bot Telegram
echo 2. Quella del Server Web
echo.
echo Puoi ridurre questa finestra a icona o chiuderla.
pause