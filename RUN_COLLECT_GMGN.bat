@echo off
rem [K189 27/11] Collector K1 tanpa Gecko: discovery GMGN trending + candle GMGN
rem + metadata DexScreener. Jalan tiap 30 menit, simpan semua pool (--no-filter).
cd /d D:\bots\trenches-playbook-bot
:loop
"..\eth-usdc-base-bot\.venv\Scripts\python.exe" -X utf8 -u tools\collect.py --network solana --n-trending 15 --trend-interval 6h --min-mcap 150000 --min-liq 30000 --discover gmgn --kline-source gmgn --snapshot-source dexscreener --no-filter
timeout /t 1800 /nobreak >nul
goto loop