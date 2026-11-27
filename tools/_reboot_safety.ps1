# [K189d 27/11] Reboot safety: task tetap hidup tanpa login interaktif.
# WAJIB Administrator (UAC). Tanpa simpan password: LogonType S4U.
$ErrorActionPreference = 'Stop'
$root = 'D:\bots\trenches-playbook-bot'
$user = "$env:COMPUTERNAME\$env:USERNAME"
$bk   = Join-Path $root 'logs\task_backup'

$pr = New-Object Security.Principal.WindowsPrincipal([Security.Principal.WindowsIdentity]::GetCurrent())
if (-not $pr.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
    "BUKAN_ADMIN: jalankan ulang sebagai Administrator"
    exit 1
}

New-Item -ItemType Directory -Force -Path $bk | Out-Null
$tasks = @('TrenchesK1Paper','TrenchesCollectGMGN','TrenchesLivePaperSOL','RegimeEngine')

# 1. BACKUP: pakai Export-ScheduledTask (UTF-16 + BOM, format yang diterima
#    Register-ScheduledTask -Xml). Tulis ANSI/UTF8 lewat '>' pernah menghasilkan
#    file yang tidak bisa dipulihkan, jadi jangan pakai redirection.
foreach ($t in $tasks) {
    $f = Join-Path $bk ("$t.xml")
    try {
        $xml = Export-ScheduledTask -TaskName $t
        Set-Content -Path $f -Value $xml -Encoding Unicode
        $null = [xml](Get-Content -Raw -Path $f)   # validasi bisa dibaca balik
        "backup OK   $t ($([math]::Round((Get-Item $f).Length/1kb,1)) KB)"
    } catch { "backup FAIL $t : " + $_.Exception.Message }
}

# 2. RegimeEngine sedang RUNNING (daemon) -> hentikan dulu, kalau tidak
#    perubahan principal ditolak.
schtasks /end /tn 'RegimeEngine' 2>$null | Out-Null
Start-Sleep -Seconds 3

# 3. principal S4U: jalan walau user tidak login, password tidak disimpan
$prin = New-ScheduledTaskPrincipal -UserId $user -LogonType S4U -RunLevel Limited
foreach ($t in $tasks) {
    try { Set-ScheduledTask -TaskName $t -Principal $prin | Out-Null; "s4u OK   $t" }
    catch { "s4u FAIL $t : " + $_.Exception.Message }
}

# 4. RegimeEngine: start saat boot + ulang tiap 10 menit kalau mati.
#    RUN_REGIME.bat memblok (loop) -> selama hidup, IgnoreNew menahan duplikat.
$t1 = New-ScheduledTaskTrigger -AtStartup
$t2 = New-ScheduledTaskTrigger -Once -At (Get-Date).AddMinutes(2) `
        -RepetitionInterval (New-TimeSpan -Minutes 10)
try {
    Set-ScheduledTask -TaskName 'RegimeEngine' -Trigger @($t1, $t2) | Out-Null
    "trigger OK RegimeEngine (boot + tiap 10m)"
} catch { "trigger FAIL RegimeEngine : " + $_.Exception.Message }

# 5. hidupkan lagi lane regime
schtasks /run /tn 'RegimeEngine' | Out-Null
Start-Sleep -Seconds 20

# 6. verifikasi: Logon Mode harus berubah, RegimeEngine harus Running
""
foreach ($t in $tasks) {
    $v = (schtasks /query /tn $t /fo list /v) -join "`n"
    $lm = if ($v -match 'Logon Mode:\s*(.+)') { $Matches[1].Trim() } else { '?' }
    $st = if ($v -match 'Status:\s*(.+)')    { $Matches[1].Trim() } else { '?' }
    "{0,-20} logon={1} | status={2}" -f $t, $lm, $st
}
