@echo off
REM ============================================================
REM  REGISTER_RH.bat - Daftarkan task RH Chain bot
REM  Jalankan sebagai ADMINISTRATOR
REM ============================================================
cd /d C:\Users\akunp\.cursor\projects\empty-window\trenches-playbook-bot

echo [1/2] Mendaftarkan TrenchesLivePaperRH (24/7 live paper RH)...
schtasks /create /tn "TrenchesLivePaperRH" /tr "C:\Users\akunp\.cursor\projects\empty-window\trenches-playbook-bot\RUN_LIVE_PAPER_RH.bat" /sc onlogon /rl highest /f

echo [2/2] Mendaftarkan TrenchesCollectRH (tiap 6 jam)...
schtasks /create /tn "TrenchesCollectRH" /tr "C:\Users\akunp\.cursor\projects\empty-window\trenches-playbook-bot\RUN_COLLECT_RH.bat" /sc hourly /mo 6 /rl highest /f

echo.
echo [OK] Task RH Chain terdaftar.
echo   TrenchesLivePaperRH : 24/7 saat login (track RH pools)
echo   TrenchesCollectRH    : collect RH tiap 6 jam
echo.
pause
