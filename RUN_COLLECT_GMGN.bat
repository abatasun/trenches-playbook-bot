@echo off
rem [K189] Collector K1 tanpa Gecko - single pass (cadence: Task Scheduler)
rem discovery GMGN trending + candle GMGN + metadata DexScreener
cd /d D:\bots\trenches-playbook-bot
set PY=..\eth-usdc-base-bot\.venv\Scripts\python.exe
%PY% -X utf8 -u tools\collect.py --network solana --n-trending 15 --trend-interval 6h --min-mcap 150000 --min-liq 30000 --discover gmgn --kline-source gmgn --snapshot-source dexscreener --no-filter
if "%ERRORLEVEL%"=="3" exit /b 0