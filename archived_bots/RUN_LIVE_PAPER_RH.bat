@echo off
REM ============================================================
REM  RUN_LIVE_PAPER_RH.bat - Trenches Live Paper RH CHAIN (PAPER)
REM  Track pool Robinhood Chain (data/robinhood_pools/*.csv)
REM ============================================================
cd /d C:\Users\akunp\.cursor\projects\empty-window\trenches-playbook-bot
echo [Trenches] RH Chain Live Paper Runner (PAPER ONLY - tidak ada order nyata)
echo.
..\eth-usdc-base-bot\.venv\Scripts\python.exe -X utf8 tools\live_paper.py --network robinhood --interval 900 --max-pools 28 --capital 1000
echo.
echo [Trenches] RH Runner berhenti. (exit code %ERRORLEVEL%)
