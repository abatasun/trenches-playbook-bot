# K240 07/12: kill engine RH elevated (PID live) lalu task RegimeEngine restart dgn config baru.
# ASCII only. Pola _k239_kill.ps1 (SOL).
$ErrorActionPreference = "Continue"
$LOG = "D:\bots\trenches-playbook-bot\logs\k240_restart.log"
$ts = Get-Date -Format "HH:mm:ss"
"[$ts] K240 restart START" | Out-File $LOG -Encoding ascii

schtasks /End /TN "RegimeEngine" | Out-Null
"[$ts] task RegimeEngine ended" | Out-File $LOG -Append -Encoding ascii

Start-Sleep -Seconds 3

# PID engine ditemukan via psutil (venv eth-usdc-base-bot, age>60m): 4196 + pasangan shim
foreach ($pid2 in 4196, 14460, 6928, 14440) {
    $pr = Get-Process -Id $pid2 -ErrorAction SilentlyContinue
    if ($pr) {
        try {
            $pr.Kill()
            "[$ts] killed $pid2" | Out-File $LOG -Append -Encoding ascii
        } catch {
            "[$ts] kill $pid2 GAGAL: $($_.Exception.Message)" | Out-File $LOG -Append -Encoding ascii
        }
    } else {
        "[$ts] $pid2 sudah mati" | Out-File $LOG -Append -Encoding ascii
    }
}

Start-Sleep -Seconds 2
$left = @(Get-Process -Id 4196,14460,6928,14440 -ErrorAction SilentlyContinue)
if ($left.Count -gt 0) {
    "[$ts] VERIFIKASI GAGAL: $($left.Count) masih hidup" | Out-File $LOG -Append -Encoding ascii
} else {
    "[$ts] VERIFIKASI OK: engine lama mati semua" | Out-File $LOG -Append -Encoding ascii
}

schtasks /Run /TN "RegimeEngine" | Out-Null
"[$ts] task /run ditembakkan" | Out-File $LOG -Append -Encoding ascii
Get-Content $LOG -Tail 8
