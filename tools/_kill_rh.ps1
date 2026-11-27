$rows = Get-CimInstance Win32_Process | Where-Object {
    ($_.CommandLine -like '*regime_live*') -and ($_.CommandLine -notlike '*regime_live_sol*')
}
foreach ($x in $rows) { taskkill /PID $x.ProcessId /T /F }
"killed=" + @($rows).Count
