@echo off
rem [K189] K1 live paper Solana - single pass (cadence: Task Scheduler)
rem Candle: GMGN | metadata: DexScreener (tanpa Gecko)
cd /d D:\bots\trenches-playbook-bot
set PY=..\eth-usdc-base-bot\.venv\Scripts\python.exe
set K1_CANDLE_SRC=gmgn
%PY% -X utf8 -u tools\live_paper.py --network solana --interval 900 --max-pools 20 --capital 1000
if "%ERRORLEVEL%"=="3" exit /b 0