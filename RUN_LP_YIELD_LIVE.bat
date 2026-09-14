@echo off
REM LP Yield Bot - Live Paper Runner (24/7)
REM Pool: NET/USDG 1.5% (Robinhood Chain) | capital $6,000 | PAPER ONLY
chcp 65001 >nul
title LP Yield Bot (paper)
cd /d C:\Users\akunp\.cursor\projects\empty-window\trenches-playbook-bot

:loop
echo [LP Yield] Live Paper Runner starting (24/7)
echo [LP Yield] Mode: PAPER (safety lock - tidak ada order nyata)
echo.
"..\eth-usdc-base-bot\.venv\Scripts\python.exe" -X utf8 -u -m lp_yield_live
echo [LP Yield] Runner berhenti. (exit code %ERRORLEVEL%)
timeout /t 15 /nobreak >nul
goto loop
