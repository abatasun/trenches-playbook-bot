@echo off
REM Regime Engine v2 - Live Paper Runner (24/7) - SATU bot utuh PDF playbook
REM Universe: RH chain (MAJOR + MICRO/MID watchlist) | capital $1,000/token | PAPER ONLY
chcp 65001 >nul
title Regime Engine (paper)
cd /d D:\bots\trenches-playbook-bot

rem [K241a round-5 SEMENTARA] bersihkan hang-pair elevated (3656/18700/20084).
rem Blok ini DIHAPUS setelah bersih.
taskkill /F /PID 3656 /T >nul 2>&1
taskkill /F /PID 18700 /T >nul 2>&1
taskkill /F /PID 20084 /T >nul 2>&1

rem [K241a round-4 SEMENTARA] bunuh engine lama elevated (6528) + pendamping (14940).
rem Blok ini DIHAPUS setelah engine baru hidup.
taskkill /F /PID 6528 /T >nul 2>&1
taskkill /F /PID 14940 /T >nul 2>&1

REM [09/10] Saklar risk-cap K82 (env dibaca engine). 30 = default = perilaku
REM tak berubah. Set 12 = keputusan RISIKO murni (bukan alpha) -> butuh restart.
rem [K189 27/11] kuota Gecko: 6s/call (10 req/menit); lane RH = offset 0 (patokan stagger)
if not defined GECKO_MIN_GAP_S set GECKO_MIN_GAP_S=6
if not defined REGIME_CYCLE_OFFSET_MIN set REGIME_CYCLE_OFFSET_MIN=0
if not defined RISK_MAX_OPEN set RISK_MAX_OPEN=30

rem [K259b 30/12] restart sekali utk muat kode K259 (GMGN RH fail-closed)
if not exist logs\k259_regime_restart_done (
%PY% -X utf8 -c "import psutil,time,os;[p.kill() for p in psutil.process_iter(['pid','name','cmdline','create_time']) if p.info['name'] and p.info['name'].lower().startswith('python') and p.info['create_time'] < time.time()-300 and p.pid != os.getpid() and (p.info['cmdline'] is None or any('regime_live' in (c or '') for c in p.info['cmdline']))]"
  type nul > logs\k259_regime_restart_done
  echo [bat] K259b restart-clean executed >> logs\k1_console.log
)
:loop
echo [Regime] Engine v2 starting (24/7)
echo [Regime] Mode: PAPER (safety lock - tidak ada order nyata)
echo.
"..\eth-usdc-base-bot\.venv\Scripts\python.exe" -X utf8 -u -m regime_live
set RC=%ERRORLEVEL%
echo [Regime] Runner berhenti. (exit code %RC%)
if "%RC%"=="3" (
  echo [Regime] Instance lain masih hidup - launcher keluar, TIDAK restart.
  exit /b 0
)
timeout /t 15 /nobreak >nul
goto loop
