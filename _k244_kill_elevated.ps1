# K244 09/12: kill engine RH elevated - PRESISI via CommandLine (dijalankan ELEVATED via UAC).
# Tanpa blind-kill semua python (K1Paper dll aman). ASCII only.
$ErrorActionPreference = "Continue"
$LOG = "D:\bots\trenches-playbook-bot\logs\k244_restart.log"
$ts = Get-Date -Format "HH:mm:ss"
"[$ts] K244 elevated kill START (UAC accepted)" | Out-File $LOG -Append -Encoding ascii

schtasks /End /TN "RegimeEngine" | Out-Null
"[$ts] schtasks /End RegimeEngine done" | Out-File $LOG -Append -Encoding ascii

Start-Sleep -Seconds 3

$targets = @()
$procs = Get-CimInstance Win32_Process -Filter "Name='python.exe'"
foreach ($p in $procs) {
  if ($null -ne $p.CommandLine -and $p.CommandLine -match 'regime_live') {
    $targets += $p.ProcessId
    "[$ts] match regime_live PID=$($p.ProcessId)" | Out-File $LOG -Append -Encoding ascii
  }
}
if ($targets.Count -eq 0) {
  "[$ts] TIDAK ADA match regime_live - stop tanpa kill (anti blind-kill)" | Out-File $LOG -Append -Encoding ascii
} else {
  foreach ($pid2 in ($targets | Sort-Object -Unique)) {
    try {
      Stop-Process -Id $pid2 -Force -ErrorAction Stop
      "[$ts] killed $pid2" | Out-File $LOG -Append -Encoding ascii
    } catch {
      "[$ts] kill $pid2 GAGAL: $($_.Exception.Message)" | Out-File $LOG -Append -Encoding ascii
    }
  }
}
Start-Sleep -Seconds 2
$left = Get-CimInstance Win32_Process -Filter "Name='python.exe'" | Where-Object { $null -ne $_.CommandLine -and $_.CommandLine -match 'regime_live' }
"[$ts] sisa regime_live: $(@($left).Count)" | Out-File $LOG -Append -Encoding ascii
"[$ts] K244 elevated kill SELESAI" | Out-File $LOG -Append -Encoding ascii
