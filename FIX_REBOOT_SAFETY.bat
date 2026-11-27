@echo off
rem [K189d 27/11] Reboot safety untuk lane trenches (K1, collector, SOL, RegimeEngine).
rem Klik kanan - Run as administrator, ATAU double-click lalu pilih Yes di UAC.
rem Tidak menyimpan password: memakai S4U (run whether user is logged on or not).
setlocal
cd /d D:\bots\trenches-playbook-bot

net session >nul 2>&1
if not "%ERRORLEVEL%"=="0" (
    echo Meminta hak Administrator ^(klik Yes di dialog UAC^)...
    powershell -NoProfile -Command "Start-Process -FilePath '%~f0' -Verb RunAs"
    exit /b
)

echo ==== Mode Administrator OK, mendaftarkan task... ====
powershell -NoProfile -ExecutionPolicy Bypass -File "D:\bots\trenches-playbook-bot\tools\_reboot_safety.ps1"
echo.
echo Selesai. Log: D:\bots\trenches-playbook-bot\logs\_reboot_safety.log
pause
