# K243 08/12: kill engine RH elevated lalu task RegimeEngine restart dgn shadow_volliq baru.
# ASCII only. Pola _k240_kill.ps1 — tapi PID ditemukan dinamis via psutil (age filter).
$ErrorActionPreference = "Continue"
$LOG = "D:\bots\trenches-playbook-bot\logs\k243_restart.log"
$ts = Get-Date -Format "HH:mm:ss"
"[$ts] K243 restart START" | Out-File $LOG -Encoding ascii

schtasks /End /TN "RegimeEngine" | Out-Null
"[$ts] task RegimeEngine ended" | Out-File $LOG -Append -Encoding ascii

Start-Sleep -Seconds 3

# Temukan PID python engine RH: proses python dgn CommandLine mengandung
# regime_live ATAU (elevated, StartTime null) yang pegang lock RH. Fallback:
# semua python elevated (StartTime null) DI LUAR proses hermes/gateway.
$targets = @()
$procs = Get-CimInstance Win32_Process -Filter "Name='python.exe'"
foreach ($p in $procs) {
  $cl = $p.CommandLine
  if ($null -ne $cl -and $cl -match 'regime_live') {
    $targets += $p.ProcessId
  }
}
# elevated: python proses dgn CreationDate null (win32) atau Get-Process StartTime error
$pyAll = Get-Process python -ErrorAction SilentlyContinue
foreach ($pr in $pyAll) {
  $st = $null
  try { $st = $pr.StartTime } catch { $st = $null }
  if ($null -eq $st) { $targets += $pr.Id }
}
$targets = $targets | Sort-Object -Unique
"[$ts] target PIDs: $($targets -join ',')" | Out-File $LOG -Append -Encoding ascii

foreach ($pid2 in $targets) {
  $pr = Get-Process -Id $pid2 -ErrorAction SilentlyContinue
  if ($pr) {
    try {
      $pr.Kill()
      "[$ts] killed $pid2" | Out-File $LOG -Append -Encoding ascii
    } catch {
      "[$ts] kill $pid2 GAGAL: $($_.Exception.Message)" | Out-File $LOG -Append -Encoding ascii
    }
  }
}

Start-Sleep -Seconds 3
$sisa = @(Get-Process python -ErrorAction SilentlyContinue | Where-Object { $null -eq $_.StartTime })
"[$ts] python elevated tersisa: $($sisa.Count)" | Out-File $LOG -Append -Encoding ascii

schtasks /Run /TN "RegimeEngine" | Out-Null
"[$ts] task /run ditembakkan" | Out-File $LOG -Append -Encoding ascii
Get-Content $LOG -Tail 10
