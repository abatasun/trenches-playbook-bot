@echo off
REM ============================================================
REM  RUN_COLLECT_RH.bat - Collect pool trending Robinhood Chain
REM  Dipanggil oleh Task Scheduler "TrenchesCollectRH" tiap 6 jam
REM ============================================================
cd /d C:\Users\akunp\.cursor\projects\empty-window\trenches-playbook-bot
echo [Trenches] Collect RH Chain pools...
..\eth-usdc-base-bot\.venv\Scripts\python.exe tools\collect.py --network robinhood --n-trending 10
echo [Trenches] Collect RH selesai (exit %ERRORLEVEL%)
