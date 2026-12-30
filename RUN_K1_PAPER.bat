@echo off
rem [K189] K1 live paper Solana - single pass (cadence: Task Scheduler)
rem Candle: GMGN | metadata: DexScreener (tanpa Gecko)
rem [K189d 27/11] stdout/stderr ikut dicatat: kalau task berhenti sendiri,
rem penyebabnya harus terbaca (sebelumnya hilang bersama console window).
cd /d D:\bots\trenches-playbook-bot
set PY=..\eth-usdc-base-bot\.venv\Scripts\python.exe
set K1_CANDLE_SRC=gmgn
rem [K257 30/12] bunuh zombie live_paper elevated (restart self-cleaning, sekali):
rem kalau log k257_zombie_done belum ada, kill proses live_paper.py lama dulu.
if not exist logs\k257_zombie_done (
  powershell -NoProfile -Command "Get-CimInstance Win32_Process -Filter \"Name='python.exe'\" | Where-Object { $_.CommandLine -match 'live_paper\.py' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }"
  powershell -NoProfile -Command "Get-Process python -ErrorAction SilentlyContinue | Where-Object { $_.Id -in @(7924,7076) } | Stop-Process -Force -ErrorAction SilentlyContinue"
  type nul > logs\k257_zombie_done
  echo [bat] K257 zombie-clean executed >> logs\k1_console.log
)
rem [K258 30/12] restart sekali utk muat kode K258 (rugcheck layer kedua)
if not exist logs\k258_restart_done (
  powershell -NoProfile -Command "Get-CimInstance Win32_Process -Filter \"Name='python.exe'\" | Where-Object { $_.CommandLine -match 'live_paper\.py' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }"
  type nul > logs\k258_restart_done
  echo [bat] K258 restart-clean executed >> logs\k1_console.log
)
echo. >> logs\k1_console.log
rem [K258b 30/12] retry: kill via lock-owner detection (psutil) — cmdline tak terbaca
if not exist logs\k258b_restart_done (
  %PY% -X utf8 -c "import psutil,sys;[p.kill() for p in psutil.process_iter(['pid','name','cmdline','create_time']) if p.info['name'] and p.info['name'].lower().startswith('python') and p.info['create_time'] < __import__('time').time()-300 and (p.info['cmdline'] is None or any('live_paper' in (c or '') for c in p.info['cmdline'])) and p.pid != __import__('os').getpid()]"
  type nul > logs\k258b_restart_done
  echo [bat] K258b retry executed >> logs\k1_console.log
)
echo. >> logs\k1_console.log
echo ===== run %DATE% %TIME% ===== >> logs\k1_console.log
%PY% -X utf8 -u tools\live_paper.py --network solana --interval 900 --max-pools 20 --capital 1000 >> logs\k1_console.log 2>&1
set RC=%ERRORLEVEL%
if not "%RC%"=="0" echo [bat] python exit=%RC% >> logs\k1_console.log
if "%RC%"=="3" exit /b 0
exit /b %RC%
