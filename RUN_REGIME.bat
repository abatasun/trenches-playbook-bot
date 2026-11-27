@echo off
REM Regime Engine v2 - Live Paper Runner (24/7) - SATU bot utuh PDF playbook
REM Universe: RH chain (MAJOR + MICRO/MID watchlist) | capital $1,000/token | PAPER ONLY
chcp 65001 >nul
title Regime Engine (paper)
cd /d D:\bots\trenches-playbook-bot

REM [09/10] Saklar risk-cap K82 (env dibaca engine). 30 = default = perilaku
REM tak berubah. Set 12 = keputusan RISIKO murni (bukan alpha) -> butuh restart.
rem [K189 27/11] kuota Gecko: 6s/call (10 req/menit); lane RH = offset 0 (patokan stagger)
if not defined GECKO_MIN_GAP_S set GECKO_MIN_GAP_S=6
if not defined REGIME_CYCLE_OFFSET_MIN set REGIME_CYCLE_OFFSET_MIN=0
if not defined RISK_MAX_OPEN set RISK_MAX_OPEN=30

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
