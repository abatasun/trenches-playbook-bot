@echo off
title Mirror Bot Live Monitor (30m + fastL1)
chcp 65001 >nul
cd /d C:\Users\akunp\.cursor\projects\empty-window\trenches-playbook-bot
:loop
cls
echo ============================================================
echo   MIRROR BOT - LIVE MONITOR  (%date% %time%)
echo   Paper | 8 wallet | refresh 30s
echo ============================================================
echo   PnL PER WALLET (unit-sanity, grading A/B/C):
echo.
"..\\eth-usdc-base-bot\\.venv\\Scripts\\python.exe" tools\\mirror_pnl_by_wallet.py
echo.
echo   15 TRADE TERAKHIR:
echo   ----------------------------------------------------------
powershell -NoProfile -Command "Get-Content logs\follower_journal.csv -Tail 15"
echo.
echo   --- LogWatcher (fastL1) 5 event terakhir ---
powershell -NoProfile -Command "Get-Content logs\logwatcher_journal.csv -Tail 5"
echo.
echo --- next refresh 30s ---
timeout /t 30 /nobreak >nul
goto loop
