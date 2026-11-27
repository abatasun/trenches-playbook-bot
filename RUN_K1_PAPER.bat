@echo off
rem [K189] K1 live paper Solana - single pass (cadence: Task Scheduler)
rem Candle: GMGN | metadata: DexScreener (tanpa Gecko)
rem [K189d 27/11] stdout/stderr ikut dicatat: kalau task berhenti sendiri,
rem penyebabnya harus terbaca (sebelumnya hilang bersama console window).
cd /d D:\bots\trenches-playbook-bot
set PY=..\eth-usdc-base-bot\.venv\Scripts\python.exe
set K1_CANDLE_SRC=gmgn
echo. >> logs\k1_console.log
echo ===== run %DATE% %TIME% ===== >> logs\k1_console.log
%PY% -X utf8 -u tools\live_paper.py --network solana --interval 900 --max-pools 20 --capital 1000 >> logs\k1_console.log 2>&1
set RC=%ERRORLEVEL%
if not "%RC%"=="0" echo [bat] python exit=%RC% >> logs\k1_console.log
if "%RC%"=="3" exit /b 0
exit /b %RC%
