$ErrorActionPreference = "Continue"
$LOG = "D:\bots\trenches-playbook-bot\logs\k243_restart.log"
$ts = Get-Date -Format "HH:mm:ss"
"[$ts] K243 elevated kill START" | Out-File $LOG -Append -Encoding ascii

Stop-ScheduledTask -TaskName "RegimeEngine" -ErrorAction SilentlyContinue
"[$ts] task RegimeEngine stopped" | Out-File $LOG -Append -Encoding ascii

taskkill /F /PID 14036 /T 2>$null
taskkill /F /PID 21852 /T 2>$null
Start-Sleep -Seconds 3

$left = Get-CimInstance Win32_Process -Filter "Name like 'python%'" |
  Where-Object { $_.CreationDate -lt (Get-Date).AddMinutes(-30) }
if (@($left).Count -gt 0) {
  "[$ts] GAGAL: $($left.Count) python lama masih hidup" | Out-File $LOG -Append -Encoding ascii
  $left | ForEach-Object { "[$ts]   sisa PID=$($_.ProcessId) start=$($_.CreationDate)" | Out-File $LOG -Append -Encoding ascii }
} else {
  "[$ts] VERIFIKASI OK: semua python lama mati" | Out-File $LOG -Append -Encoding ascii
  Start-ScheduledTask -TaskName "RegimeEngine"
  "[$ts] RegimeEngine DIJALANKAN ulang (kode K243)" | Out-File $LOG -Append -Encoding ascii
}
