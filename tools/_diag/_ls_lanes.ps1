$p = 'live_paper' + '.py'
Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -like "*$p*" } | ForEach-Object {
    $c = $_.CommandLine
    if ($c.Length -gt 90) { $c = $c.Substring(0, 90) }
    "{0} | {1}" -f $_.ProcessId, $c
}
