@echo off
REM ============================================================
REM  RUN_LIVE_PAPER.bat - Trenches Playbook Bot (PAPER ONLY)
REM
REM  Menjalankan live paper runner 24/7.
REM  PAPER ONLY - tidak ada order sungguhan (safety lock).
REM
REM  Setup untuk Task Scheduler Windows:
REM   schtasks /create /tn "TrenchesLivePaper" /tr "%~f0" /sc onlogon /rl highest
REM ============================================================
cd /d "%~dp0"
set PYTHONPATH=%CD%

REM -- SAFETY LOCK: force paper mode, jangan pernah live ----------
set TRENCHES_MODE=paper

echo [Trenches] Live Paper Runner starting (24/7)
echo [Trenches] Mode: PAPER (safety lock - tidak ada order nyata)
echo [Trenches] Wallet:  %BIRDEYE_API_KEY:0=%-OFF
echo [Trenches] GMGN:    %GMGN_API_KEY:0=%-OFF
echo.

REM Pakai venv dari eth-usdc-base-bot (repo ini tidak punya .venv sendiri)
..\eth-usdc-base-bot\.venv\Scripts\python.exe -X utf8 tools\live_paper.py --interval 900 --max-pools 20 --capital 1000

echo.
echo [Trenches] Runner berhenti. (exit code %ERRORLEVEL%)
