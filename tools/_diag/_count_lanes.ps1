$p = 'live_paper' + '.py'
$q = 'collect' + '.py'
$k = 'regime_live'
$lp = @(Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -like "*$p*" }).Count
$cl = @(Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -like "*$q*" }).Count
$rg = @(Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -like "*$k*" }).Count
"live_paper=$lp collect=$cl regime=$rg"
