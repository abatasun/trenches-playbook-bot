@echo off
REM ============================================================
REM  RUN_COLLECT.bat - Collect pool trending (filter kandidat reclaim)
REM  Dipanggil oleh Task Scheduler "TrenchesCollect" tiap 6 jam.
REM
REM  Mengambil trending pool Solana, simpan yang ELIGIBLE
REM  (pump>=100%, retrace, vol>=2000) ke data/pools/.
REM  Live paper runner akan otomatis track pool baru di cycle berikutnya.
REM ============================================================
cd /d "%~dp0"
set PYTHONPATH=%CD%

echo [%date% %time%] Trenches Collect starting...

..\eth-usdc-base-bot\.venv\Scripts\python.exe -X utf8 tools\collect.py --n-trending 20 --tf hour >> logs\collect_solana.log 2>&1

echo [%date% %time%] Collect selesai. Total pool: 
dir /b data\pools\*.csv 2>nul | find /c ".csv"
