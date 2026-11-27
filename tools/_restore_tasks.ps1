# [K189d] Rollback task dari logs\task_backup\*.xml (butuh Administrator).
$ErrorActionPreference = 'Continue'
$bk = 'D:\bots\trenches-playbook-bot\logs\task_backup'
$pr = New-Object Security.Principal.WindowsPrincipal([Security.Principal.WindowsIdentity]::GetCurrent())
if (-not $pr.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
    "BUKAN_ADMIN: jalankan ulang sebagai Administrator"; exit 1
}
foreach ($t in @('TrenchesK1Paper','TrenchesCollectGMGN','TrenchesLivePaperSOL','RegimeEngine')) {
    $f = Join-Path $bk "$t.xml"
    if (-not (Test-Path $f)) { "backup tidak ada: $t"; continue }
    try {
        schtasks /end /tn $t 2>$null | Out-Null
        Register-ScheduledTask -TaskName $t -Xml (Get-Content -Raw -Path $f) -Force | Out-Null
        "restore OK   $t"
    } catch { "restore FAIL $t : " + $_.Exception.Message }
}
try { schtasks /run /tn 'RegimeEngine' | Out-Null } catch {}
