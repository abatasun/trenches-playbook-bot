@echo off
REM ============================================================
REM  REGISTER_SOLANA.bat - Daftarkan task Regime Engine SOLANA (paper)
REM  Jalankan sebagai ADMINISTRATOR
REM  [K188 27/11] Instance terpisah dari RH: direktori D:\bots\trenches-solana.
REM ============================================================
cd /d D:\bots\trenches-playbook-bot

echo [1/1] Mendaftarkan TrenchesLivePaperSOL (24/7 live paper SOLANA)...
schtasks /create /tn "TrenchesLivePaperSOL" /tr "D:\bots\trenches-playbook-bot\RUN_SOLANA.bat" /sc onlogon /rl highest /f

echo.
echo [OK] Task SOLANA terdaftar.
echo   TrenchesLivePaperSOL : 24/7 saat login (track pool Solana, PAPER)
echo.
pause
