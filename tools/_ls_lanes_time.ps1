$p = 'live_paper' + '.py'
Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -like "*$p*" } |
    Select-Object ProcessId, CreationDate | ForEach-Object { "{0} {1}" -f $_.ProcessId, $_.CreationDate }
