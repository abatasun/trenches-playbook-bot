# [K189d 27/11] Cek opsi reboot-safety tanpa password: hak admin + task SYSTEM.
$out = @()
$id = [Security.Principal.WindowsIdentity]::GetCurrent()
$pr = New-Object Security.Principal.WindowsPrincipal($id)
$out += "user=" + $id.Name
$out += "admin=" + $pr.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
$out += "in_admin_group=" + (@(Get-LocalGroupMember -Group 'Administrators' -ErrorAction SilentlyContinue |
    Where-Object { $_.Name -like "*$env:USERNAME" }).Count)

# uji task SYSTEM (butuh admin kalau /ru SYSTEM)
$r = schtasks /create /tn 'TrenchesSYSTest' /tr "cmd /c echo sys-ok> D:\bots\trenches-playbook-bot\logs\_sys_test.txt" /sc once /st 23:59 /ru SYSTEM /f 2>&1
$out += "create_system=" + ($r -join ' ')
if ($r -match 'SUCCESS') {
    schtasks /run /tn 'TrenchesSYSTest' | Out-Null
    Start-Sleep -Seconds 5
    if (Test-Path 'D:\bots\trenches-playbook-bot\logs\_sys_test.txt') { $out += "system_run=OK" } else { $out += "system_run=NOFILE" }
    schtasks /delete /tn 'TrenchesSYSTest' /f | Out-Null
    Remove-Item 'D:\bots\trenches-playbook-bot\logs\_sys_test.txt' -ErrorAction SilentlyContinue
}
$out
