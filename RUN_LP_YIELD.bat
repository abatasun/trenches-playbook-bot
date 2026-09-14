@echo off
REM LP Yield Bot - paper LP NET/USDG 1.5% Robinhood Chain
cd /d C:\Users\akunp\.cursor\projects\empty-window\trenches-playbook-bot
set PYTHONPATH=%CD%\src
..\eth-usdc-base-bot\.venv\Scripts\python.exe -X utf8 -m lp_yield.cli run >> logs\lp_yield_run.log 2>&1
