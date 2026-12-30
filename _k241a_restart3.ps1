# K241a round-3: bunuh 2 python siluman tersisa (6860/7176, pemegang lock
# regime_rh), lalu start RegimeEngine + verifikasi engine hidup dgn patch K241a.
# ASCII only.
$LOG = "D:\bots\trenches-playbook-bot\logs\k241a_restart.log"
$ts = Get-Date -Format "HH:mm:ss"
"[$ts] round-3: kill 6860+7176 via task sementara" | Out-File $LOG -Append -Encoding ascii

$killBat = "D:\bots\trenches-playbook-bot\_k241a_kill3.bat"
@"
@echo off
taskkill /F /PID 6860 /T 2>nul
taskkill /F /PID 7176 /T 2>nul
exit /b 0
"@ | Out-File $killBat -Encoding ascii

schtasks /Create /TN "K241A_KILL3" /TR "$killBat" /SC ONCE /ST 23:59 /RL HIGHEST /F | Out-Null
schtasks /Run /TN "K241A_KILL3" | Out-Null
Start-Sleep -Seconds 6
schtasks /Delete /TN "K241A_KILL3" /F | Out-Null

$left = Get-CimInstance Win32_Process -Filter "ProcessId=6860 or ProcessId=7176"
if ($left) {
  "[$ts] GAGAL: masih ada $(@($left).Count) proses" | Out-File $LOG -Append -Encoding ascii
} else {
  "[$ts] OK: 6860+7176 mati" | Out-File $LOG -Append -Encoding ascii
}

Start-Sleep -Seconds 2
schtasks /Run /TN "RegimeEngine" | Out-Null
"[$ts] RegimeEngine /run ditembakkan (round-3)" | Out-File $LOG -Append -Encoding ascii
Start-Sleep -Seconds 40

$eng = Get-CimInstance Win32_Process | Where-Object { $_.Name -like 'python*' -and $_.CreationDate -gt (Get-Date).AddMinutes(-3) }
"[$ts] python baru (<3m): $(@($eng).Count)" | Out-File $LOG -Append -Encoding ascii
foreach ($p in $eng) { "[$ts]   PID $($p.ProcessId) start $($p.CreationDate)" | Out-File $LOG -Append -Encoding ascii }
Get-Content $LOG -Tail 6
