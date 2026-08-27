@echo off
REM ============================================================
REM  REGISTER_LIVE_PAPER.bat - Daftarkan Trenches Live Paper Runner
REM  Jalankan sebagai ADMINISTRATOR (klik kanan -> Run as admin)
REM ============================================================
cd /d "%~dp0"

echo ============================================
echo  Trenches Live Paper - Task Registration
echo  Jalankan ini SEBAGAI ADMINISTRATOR
echo ============================================
echo.

schtasks /create /tn "TrenchesLivePaper" /tr "%~dp0RUN_LIVE_PAPER.bat" /sc onlogon /rl highest /f

if %ERRORLEVEL% equ 0 (
    echo.
    echo [OK] Task TrenchesLivePaper berhasil didaftarkan.
    echo [OK] Bot akan jalan otomatis setiap kali Anda login.
    echo.
    echo Untuk menghentikan: jalankan STOP_LIVE_PAPER.bat
    echo Untuk melihat log:  logs/live_journal.csv
    echo Untuk status:       logs/live_state/
) else (
    echo.
    echo [FAIL] Gagal mendaftarkan task.
    echo Pastikan Anda menjalankan sebagai ADMINISTRATOR.
    echo Klik kanan file ini -> Run as administrator
)

pause