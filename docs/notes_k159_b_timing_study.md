# K159 — Studi Timing Entry B_MOMENTUM (10/11, opsi C)

Pertanyaan: "apakah perlu filter timing khusus utk B?" — studi read-only dari
data yang sudah ada (tanpa perubahan perilaku).

## Sumber data

| Sumber | Isi | n |
|---|---|---|
| `logs/regime_entry_bars/*.json` (69 file, sejak 01/11) | snapshot 100 bar 4h per BUY | 18 B closed (1 open) |
| `logs/regime_journal.csv` | outcome FIFO per tranche | n=18 |
| `logs/regime_shadow_ind_entry.jsonl` (K139) | rsi14/pc1/pc3/vr per BUY — LIVE sejak restart 23:31 | 0 (belum ada BUY) |
| `logs/regime_shadow_bs_entry.jsonl` (K151) | buy/sell imbalance 5m/1h + fetch delay | 6 |
| `logs/regime_b_ladder_shadow.jsonl` | ratio entry_px/pre-peak per bar, 43 token | 456 bar real |

Metode: fitur dihitung dari bars_4h pada file entry, outcome dari pairing FIFO
jurnal (tranche 0x000de6 dihitung per-BUY). OOS = split-waktu di median ts.

## Hasil fitur B (n=17 closed, median split W vs L)

| Fitur | W | L | Catatan |
|---|---|---|---|
| **RSI-14 entry** | **med 78,1** | **med 53,0** | kandidat terkuat |
| mom3 (3-bar %) | +34,8 | +0,03 | lihat OOS |
| bars sejak peak | 1 | 8 | suggestif, n kecil |
| dist vs peak 20b | -8,4% | -6,7% | tak monoton |
| vol_ratio bars | 2,17 | 1,80 | lemah |

## Kandidat 1: RSI>=70 saat entry B — LOLOS sign-stability

| Window | RSI>=70 | RSI<70 |
|---|---|---|
| half1 (lama) | n=2, 2W/0L, **+13,5** | n=7, 0W/7L, **-46,0** |
| half2 (baru) | n=4, 2W/2L, **+1,8** | n=4, 1W/3L, **-11,2** |
| total | n=6, 4W/2L, **+15,3** | n=11, 1W/10L, **-57,2** |

Tanda stabil di kedua half. **Koroborasi independen**: catatan studi K139
(n=38, rekonstruksi 15/10–04/11) di docstring `shadow_ind_entry.py` —
"di B justru winner RSI med 79 vs loser 53". Dua pengukuran terpisah, hasil sama.

## Kandidat yang GAGAL / belum layak

- **mom3>=15**: half1 +12,9 (n=1) → half2 **-9,2** (n=5) — tanda flip, tolak.
- **dist_peak buckets**: tidak monoton (-15..-8 justru terbaik +14,1; -8..-3 -30,9).
- **bsp>=9 (peak lama)**: 1W/6L -33,3 vs baru-peak 4W/4L — menarik tapi n=7, tunda.
- **bs_entry delay**: med 14 menit sinyal→eksekusi (n=6) — study slippage nanti.
- **ladder 0.92×peak**: 6 trigger (05/11: amc/AGI/Anthropic/FABLES/STANDARD/TIBBIR) —
  semuanya tidak jadi BUY → tak ada outcome utk dinilai.

## Kombi (ilustratif, bukan rekomendasi gate)

RSI>=70 OR mom3>=15: n=7, 4W/3L, +4,3 | di luar rule: n=11, 1W/10L, -55,4.

## Kesimpulan & langkah

1. **TIDAK ada gate dipasang sekarang** — n=17 < 30, melanggar disiplin n≥30.
2. Kandidat tersimpan: **B-entry wajib RSI>=70**. Instrumen K139
   (`shadow_ind_entry`, flag `shadow_ind_entry_enabled=True`) sudah live sejak
   restart 10/11 23:31 dan menangkap rsi14 per BUY semua regime → data forward
   menumpuk otomatis pada BUY berikutnya.
3. Milestone promosi: n≥30 entry B ber-RSI (forward, gabungan dgn rekonstruksi)
   → uji A/B counterfactual (protokol skill) → baru gate + pytest.
4. Rollback instrumen: `shadow_ind_entry_enabled=False` + restart (1 flag).

Perbandingan dgn temuan audit 10/11: kelas entry "tak pernah hijau"
(TRAIL_LIVE MFE<10%, 0W/31L) di B kemungkinan besar = entry momentum lembab
(RSI<70, mom3<15). RSI>=70 adalah mekanisme paling sederhana yang memisahkan
kelas itu pada data yang ada.
