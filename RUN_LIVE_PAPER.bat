@echo off
REM ============================================================
REM  Live Paper Runner - Trenches Playbook Bot
REM  PAPER ONLY - tidak ada order sungguhan
REM
REM  Poll trending pools, jalankan state machine, paper trade,
REM  kirim alert ke Telegram (kalau TG_TOKEN/TG_CHAT diset).
REM
REM  Config: edit di bawah, atau set env TG_TOKEN / TG_CHAT
REM ============================================================
cd /d "%~dp0"
set PYTHONPATH=%CD%

echo [Trenches] Live Paper Runner starting...
echo [Trenches] Pastikan BIRDEYE_API_KEY / GMGN_API_KEY di .env untuk wallet+security layer
echo [Trenches] Mode: PAPER (safety lock - tidak ada order nyata)
echo.

REM pakai venv dari eth-usdc-base-bot (repo ini tidak punya .venv sendiri)
..\eth-usdc-base-bot\.venv\Scripts\python.exe tools\live_paper.py --interval 900 --max-pools 20 --capital 1000
pause
