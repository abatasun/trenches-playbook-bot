# K217b 02/12 - bunuh engine RH yang HUNG sejak ~14:17 (pegang lock, blokir restart kode baru).
# Jalankan ELEVATED (Run as Administrator). Aman: hanya proses python dgn cmdline '-m regime_live'
# (modul engine RH persis; regime_live_sol TIDAK kena karena lookahead (?!_sol)).
$procs = Get-CimInstance Win32_Process -Filter "Name='python.exe'" |
    Where-Object { $_.CommandLine -match 'regime_live(?!_sol)' }
if (-not $procs) {
    Write-Host "Tidak ada proses regime_live ditemukan (mungkin sudah mati)."
} else {
    foreach ($p in $procs) {
        Write-Host ("Kill PID {0}: {1}" -f $p.ProcessId, $p.CommandLine)
        Stop-Process -Id $p.ProcessId -Force -ErrorAction Continue
    }
    Write-Host "Selesai. Lock RH harusnya lepas - lanjut: schtasks /run /tn RegimeEngine"
}
