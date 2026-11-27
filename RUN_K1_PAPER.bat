@echo off
rem [K189 27/11] K1 live paper Solana: candle dari GMGN + metadata DexScreener,
rem supaya tidak menyentuh kuota Gecko (probe: 4/6 request 429 walau jeda 25s).
cd /d D:\bots\trenches-playbook-bot
set TRENCHES_NETWORK=solana
set GECKO_MIN_GAP_S=6
:loop
"..\eth-usdc-base-bot\.venv\Scripts\python.exe" -X utf8 -u tools\live_paper.py --interval 900 --max-pools 20 --capital 1000
timeout /t 30 /nobreak >nul
goto loop