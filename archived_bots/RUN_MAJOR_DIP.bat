@echo off
REM Major Dip Reclaim - Live Paper Runner (24/7)
REM Universe: MAJOR RH (mcap>$50M liq>$500K) | capital $1,000 | PAPER ONLY
chcp 65001 >nul
title Major Dip Reclaim (paper)
cd /d C:\Users\akunp\.cursor\projects\empty-window\trenches-playbook-bot

:loop
echo [Major Dip] Live Paper Runner starting (24/7)
echo [Major Dip] Mode: PAPER (safety lock - tidak ada order nyata)
echo.
"..\eth-usdc-base-bot\.venv\Scripts\python.exe" -X utf8 -u -m major_dip_live >> logs\major_dip_live.log 2>&1
echo [Major Dip] Runner berhenti. (exit code %ERRORLEVEL%)
timeout /t 15 /nobreak >nul
goto loop
