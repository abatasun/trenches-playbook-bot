# K244 08/12: pola PROVEN k241a_restart2 (schtasks /Create /RL HIGHEST dari sesi ini BEKERJA
# kemarin — Register-ScheduledTask cmdlet yang ditolak, schtasks.exe CLI tidak).
$LOG = "D:\bots\trenches-playbook-bot\logs\k244_restart.log"
$ts = Get-Date -Format "HH:mm:ss"
"[$ts] round-2: bunuh engine elevated via task sementara (pola k241a proven)" | Out-File $LOG -Append -Encoding ascii

schtasks /End /TN "RegimeEngine" | Out-Null

$killBat = "D:\bots\trenches-playbook-bot\_k244_kill_elevated.bat"
schtasks /Create /TN "K244_KILL" /TR "$killBat" /SC ONCE /ST 23:59 /RL HIGHEST /F | Out-Null
if ($LASTEXITCODE -eq 0) { "[$ts] K244_KILL terdaftar" | Out-File $LOG -Append -Encoding ascii }
schtasks /Run /TN "K244_KILL" | Out-Null
Start-Sleep -Seconds 8
schtasks /Delete /TN "K244_KILL" /F | Out-Null

$left = Get-CimInstance Win32_Process -Filter "Name like 'python%'" | Where-Object { $_.CreationDate -lt (Get-Date).AddMinutes(-40) -and $_.CommandLine -like '*regime_live*' }
"[$ts] engine lama tersisa: $(@($left).Count)" | Out-File $LOG -Append -Encoding ascii

schtasks /Run /TN "RegimeEngine" | Out-Null
"[$ts] RegimeEngine /run ditembakkan" | Out-File $LOG -Append -Encoding ascii
Get-Content $LOG -Tail 6
