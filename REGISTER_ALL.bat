@echo off
REM ============================================================
REM  REGISTER_ALL.bat - Daftarkan semua task Trenches bot
REM  Jalankan sebagai ADMINISTRATOR (klik kanan -> Run as admin)
REM
REM  Mendaftarkan 2 task:
REM    1. TrenchesLivePaper - live paper runner 24/7 (saat logon)
REM    2. TrenchesCollect   - collect trending pool tiap 6 jam
REM ============================================================
cd /d "%~dp0"

echo ============================================
echo  Trenches Bot - Task Registration
echo  Jalankan ini SEBAGAI ADMINISTRATOR
echo ============================================
echo.

echo [1/2] Mendaftarkan TrenchesLivePaper (24/7 live paper)...
schtasks /create /tn "TrenchesLivePaper" /tr "%~dp0RUN_LIVE_PAPER.bat" /sc onlogon /rl highest /f

echo [2/2] Mendaftarkan TrenchesCollect (tiap 6 jam)...
schtasks /create /tn "TrenchesCollect" /tr "%~dp0RUN_COLLECT.bat" /sc hourly /mo 6 /rl highest /f

echo.
echo [OK] Kedua task berhasil didaftarkan.
echo.
echo  TrenchesLivePaper : jalan 24/7 saat login (paper trade)
echo  TrenchesCollect    : collect pool baru tiap 6 jam
echo.
echo  STOP:  schtasks /end /tn "TrenchesLivePaper"
echo         schtasks /end /tn "TrenchesCollect"
echo.
pause
