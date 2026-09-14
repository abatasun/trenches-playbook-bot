@echo off
REM Dashboard Regime Engine - regenerate data tiap 5 menit
cd /d C:\Users\akunp\.cursor\projects\empty-window\trenches-playbook-bot
:loop
"..\eth-usdc-base-bot\.venv\Scripts\python.exe" -X utf8 tools\regime_dashboard.py >nul 2>&1
timeout /t 300 /nobreak >nul
goto loop
