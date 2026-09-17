
# K74/K82 EXTRA — @kovainvest "A System Behind a +40% Week" (CAN SLIM)
# Sumber: X article via @MichaelZTrading (17/09), full text: kova_article_can_slim.txt
# Artikel 6-tahun-pengalaman trader CAN SLIM (Minervini/O'Neil).

## MAPPING KE FLEET KITA (paralel metodologi):
| Prinsip artikel | Implementasi fleet | Status |
|---|---|---|
| Trading journal semua trade | regime_journal.csv + K80 validator | ✓ LIVE |
| Time stop 2-3 minggu | c_max_hold_bars = 24 bar (4h) | ✓ LIVE |
| Stop-loss disiplin 7-8% | SL -25%/-15% trailing + K45 cut-loss dini | ✓ LIVE |
| Position sizing rules | K82 framework (max_open/sizing_mode params) | ✓ framework |
| 3 stop-out beruntun = setengahi size | BELUM ADA | kandidat K83 |
| 5 stop-out = stop seminggu | BELUM ADA | kandidat K83 |
| Never average-down | Regime engine tidak average-down by design | ✓ |
| Market environment gate | K11(ii) market dump gate | ✓ LIVE |
| "Learn to do nothing" | SKIP entry gates (ghost/distribusi/stale) | ✓ LIVE |
| Max 25%/posisi | paper $1000 flat = by design | ✓ |

## K83 KANDIDAT (dari artikel, belum implement):
1. Losing-streak guard: 3 stop-out beruntun → size 50%; 5 → stop 1 minggu
   (artikel: "market environment shifting — sensimu lebih dulu dari sadar")
2. Climax detection: naik 25-30% dalam 2-3 minggu → trim 50%
   (relevan utk C_POSTPUMP trailing — hindari giveback)

## PESAN PENUTUP ARTIKEL (relevan utk kita):
"Memahami aturan butuh 1 jam. Menguasainya butuh 3 tahun.
Kebanyakan gagal bukan karena tidak paham — tapi karena
paham pun tidak menjalankannya."
→ Fleet kita = proses. Disiplin eksekusi = satu-satunya jalan.
