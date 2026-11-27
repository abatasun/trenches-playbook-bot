$p = 'live_paper' + '.py'
Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -like "*$p*" } |
    Select-Object ProcessId, ParentProcessId | ForEach-Object { "pid={0} ppid={1}" -f $_.ProcessId, $_.ParentProcessId }
