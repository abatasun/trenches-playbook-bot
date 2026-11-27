$p = 'live_paper' + '.py'
$q = 'collect' + '.py'
$procs = Get-CimInstance Win32_Process | Where-Object {
    ($_.CommandLine -like "*$p*") -or ($_.CommandLine -like "*$q*")
}
foreach ($x in $procs) {
    Write-Output ("kill {0} {1}" -f $x.ProcessId, $x.Name)
    taskkill /PID $x.ProcessId /T /F | Out-Null
}
Write-Output ("sisa: " + (@(Get-CimInstance Win32_Process | Where-Object { ($_.CommandLine -like "*$p*") -or ($_.CommandLine -like "*$q*") }).Count))
