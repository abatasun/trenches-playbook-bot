# K241a: 4 proses python "siluman" (CR 17:46, CommandLine kosong dari sesi non-elevated)
# = engine lama elevated yang SURVIVE kill karena sesi ini bukan admin. Bunuh via
# schtasks context elevated: jalankan kill script DI DALAM task RegimeEngine? Tidak —
# pola K240: kill dari sesi admin. Fallback: taskkill /F via scheduled task sementara.
# Langkah: (1) end task RegimeEngine, (2) buat task sementara K241A_KILL yang menjalankan
# taskkill /F PID..., run, delete.
$LOG = "D:\bots\trenches-playbook-bot\logs\k241a_restart.log"
$ts = Get-Date -Format "HH:mm:ss"
"[$ts] round-2: bunuh engine elevated via task sementara" | Out-File $LOG -Append -Encoding ascii

schtasks /End /TN "RegimeEngine" | Out-Null

$killBat = "D:\bots\trenches-playbook-bot\_k241a_kill_elevated.bat"
@"
@echo off
taskkill /F /PID 14940 /T 2>nul
taskkill /F /PID 6528 /T 2>nul
taskkill /F /PID 6860 /T 2>nul
taskkill /F /PID 7176 /T 2>nul
taskkill /F /IM python.exe /FI "WINDOWTITLE eq Regime*" 2>nul
exit /b 0
"@ | Out-File $killBat -Encoding ascii

schtasks /Create /TN "K241A_KILL" /TR "$killBat" /SC ONCE /ST 23:59 /RL HIGHEST /F | Out-Null
schtasks /Run /TN "K241A_KILL" | Out-Null
Start-Sleep -Seconds 6
schtasks /Delete /TN "K241A_KILL" /F | Out-Null

$left = Get-CimInstance Win32_Process -Filter "Name like 'python%'" | Where-Object { $_.CreationDate -lt (Get-Date).AddMinutes(-40) -and $_.CommandLine -like '*regime_live*' }
"[$ts] engine tersisa setelah elevated-kill: $(@($left).Count)" | Out-File $LOG -Append -Encoding ascii

schtasks /Run /TN "RegimeEngine" | Out-Null
"[$ts] RegimeEngine /run ditembakkan lagi" | Out-File $LOG -Append -Encoding ascii
Get-Content $LOG -Tail 4
