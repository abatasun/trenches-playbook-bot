# [K189d] Luncurkan pendaftaran task elevated (UAC) dan tangkap pesan galatnya.
$script = 'D:\bots\trenches-playbook-bot\tools\_reboot_safety.ps1'
$log    = 'D:\bots\trenches-playbook-bot\logs\_reboot_safety.log'
if (Test-Path $log) { Remove-Item $log -Force }
$inner = "& { & '$script' *>&1 | Tee-Object -FilePath '$log' }"
try {
    $p = Start-Process -FilePath 'powershell.exe' -Verb RunAs -PassThru -Wait `
        -ArgumentList @('-NoProfile','-ExecutionPolicy','Bypass','-Command',$inner)
    "LAUNCH_OK exit=" + $p.ExitCode
} catch {
    "LAUNCH_FAIL: " + $_.Exception.Message
}
if (Test-Path $log) { "--- log ---"; Get-Content $log | Select-Object -Last 25 } else { "TIDAK_ADA_LOG" }
