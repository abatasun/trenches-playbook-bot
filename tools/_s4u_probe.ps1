# [K189d 27/11] Uji apakah task bisa didaftarkan "run whether user logged on or not"
# TANPA menyimpan password (LogonType S4U). Hasil dicetak, tidak mengubah task nyata.
$ErrorActionPreference = 'Stop'
$user = "$env:COMPUTERNAME\$env:USERNAME"
$log = 'D:\bots\trenches-playbook-bot\logs\_s4u_test.txt'

$act = New-ScheduledTaskAction -Execute 'cmd.exe' -Argument "/c echo s4u-ok> `"$log`""
$prin = New-ScheduledTaskPrincipal -UserId $user -LogonType S4U -RunLevel Limited
$trig = New-ScheduledTaskTrigger -Once -At (Get-Date).AddYears(5)

try {
    Register-ScheduledTask -TaskName 'TrenchesS4UTest' -Action $act -Principal $prin -Trigger $trig -Force | Out-Null
    "REGISTER_OK user=$user"
} catch {
    "REGISTER_FAIL: " + $_.Exception.Message
    exit 1
}

schtasks /run /tn 'TrenchesS4UTest' | Out-Null
Start-Sleep -Seconds 6
if (Test-Path $log) { "RUN_OK isi=" + ((Get-Content $log -Raw).Trim()) } else { "RUN_NOFILE" }
schtasks /query /tn 'TrenchesS4UTest' /fo list /v | Select-String -Pattern 'Logon Mode|Last Result' | ForEach-Object { $_.ToString().Trim() }
schtasks /delete /tn 'TrenchesS4UTest' /f | Out-Null
Remove-Item $log -ErrorAction SilentlyContinue
