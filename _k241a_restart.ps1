# K241a 07/12: restart engine RH utk refresh-holders patch (pola _k240_kill.ps1).
# ASCII only. PID engine dicari dinamis via CIM (python -m regime_live).
$ErrorActionPreference = "Continue"
$LOG = "D:\bots\trenches-playbook-bot\logs\k241a_restart.log"
$ts = Get-Date -Format "HH:mm:ss"
"[$ts] K241a restart START" | Out-File $LOG -Encoding ascii

schtasks /End /TN "RegimeEngine" | Out-Null
"[$ts] task RegimeEngine ended" | Out-File $LOG -Append -Encoding ascii

Start-Sleep -Seconds 3

# Cari semua proses engine (python -m regime_live) + shim RUN_REGIME.bat
$eng = Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -like '*-m regime_live*' }
$bat = Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -like '*RUN_REGIME.bat*' -and $_.Name -eq 'cmd.exe' }
$ids = @()
foreach ($p in $eng) { $ids += $p.ProcessId }
foreach ($p in $bat) { $ids += $p.ProcessId }
"[$ts] target PIDs: $($ids -join ',')" | Out-File $LOG -Append -Encoding ascii

foreach ($pid2 in $ids) {
    $pr = Get-Process -Id $pid2 -ErrorAction SilentlyContinue
    if ($pr) {
        try { $pr.Kill(); "[$ts] killed $pid2" | Out-File $LOG -Append -Encoding ascii }
        catch { "[$ts] kill $pid2 GAGAL: $($_.Exception.Message)" | Out-File $LOG -Append -Encoding ascii }
    } else {
        "[$ts] $pid2 sudah mati" | Out-File $LOG -Append -Encoding ascii
    }
}

Start-Sleep -Seconds 2
$left = Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -like '*-m regime_live*' }
if ($left) {
    "[$ts] VERIFIKASI GAGAL: engine masih hidup" | Out-File $LOG -Append -Encoding ascii
} else {
    "[$ts] VERIFIKASI OK: engine lama mati" | Out-File $LOG -Append -Encoding ascii
}

schtasks /Run /TN "RegimeEngine" | Out-Null
"[$ts] task /run ditembakkan" | Out-File $LOG -Append -Encoding ascii
Get-Content $LOG -Tail 8
