@echo off
title Mirror Bot Live Monitor (30m + fastL1)
chcp 65001 >nul
cd /d C:\Users\akunp\.cursor\projects\empty-window\trenches-playbook-bot
:loop
cls
echo ============================================================
echo   MIRROR BOT - LIVE MONITOR  (%date% %time%)
echo   Paper | Grade A/B/C | 8 wallet | refresh 30s
echo ============================================================
powershell -NoProfile -Command "Get-Content logs\follower_journal.csv -Tail 15"
echo.
echo --- LogWatcher (fastL1) ---
powershell -NoProfile -Command "Get-Content logs\logwatcher_journal.csv -Tail 5"
echo.
echo --- next refresh 30s ---
timeout /t 30 /nobreak >nul
goto loop
