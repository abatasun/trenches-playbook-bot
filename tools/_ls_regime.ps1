$p = 'regime_live'
$rows = Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -like "*$p*" }
foreach ($x in $rows) {
    $c = $x.CommandLine
    if ($c.Length -gt 78) { $c = $c.Substring(0, 78) }
    "{0} ppid={1} | {2}" -f $x.ProcessId, $x.ParentProcessId, $c
}
"total=" + @($rows).Count
