@echo off
REM Follower Dashboard Live - regenerate tiap 60 detik
title Follower Paper Dashboard (live)
cd /d C:\Users\akunp\.cursor\projects\empty-window\trenches-playbook-bot
:loop
"..\eth-usdc-base-bot\.venv\Scripts\python.exe" tools\follower_dashboard.py
timeout /t 60 /nobreak >nul
goto loop