$p = 'regime_live'
Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -like "*$p*" } |
    Select-Object ProcessId, ParentProcessId, CreationDate |
    Sort-Object CreationDate |
    ForEach-Object { "{0} ppid={1} {2}" -f $_.ProcessId, $_.ParentProcessId, $_.CreationDate.ToString("HH:mm:ss") }
