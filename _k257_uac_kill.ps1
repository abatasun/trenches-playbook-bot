# K257 30/12: kill zombie live_paper elevated (PID 7924 + child 7076, start 28/12 00:17)
# lalu restart task TrenchesK1Paper dgn kode K257 (volume h1, gmgn fail-closed, net PnL).
# Target PIDs di-hardcode — proses lain (RegimeEngine, tg_bot, gateway) TIDAK disentuh.
# ASCII only. Pola _k243_uac_kill.ps1.
$ErrorActionPreference = "Continue"
$LOG = "D:\bots\trenches-playbook-bot\logs\k257_restart.log"
$ts = Get-Date -Format "HH:mm:ss"
"[$ts] K257 elevated kill START" | Out-File $LOG -Append -Encoding ascii

taskkill /F /PID 7076 /T 2>$null
taskkill /F /PID 7924 /T 2>$null
Start-Sleep -Seconds 3

$left = Get-Process -Id 7924,7076 -ErrorAction SilentlyContinue
if ($left) {
  "[$ts] GAGAL: zombie masih hidup: $($left.Id -join ',')" | Out-File $LOG -Append -Encoding ascii
} else {
  "[$ts] VERIFIKASI OK: zombie 7924/7076 mati" | Out-File $LOG -Append -Encoding ascii
  Start-ScheduledTask -TaskName "TrenchesK1Paper"
  "[$ts] TrenchesK1Paper DIJALANKAN ulang (kode K257)" | Out-File $LOG -Append -Encoding ascii
}
