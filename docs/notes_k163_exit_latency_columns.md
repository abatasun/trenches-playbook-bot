# K163 (11/11) — Kolom jurnal exit-latency (isi celah #1 K162)

## Apa

3 kolom ADITIF di ujung jurnal (37 kolom total):
- `exit_trigger_ts` — epoch kondisi exit PERTAMA terpenuhi (konfirmasi ke-1 TP/trail live)
- `exit_confirm_ts` — epoch keputusan exit final (konfirmasi ke-2 / fill)
- `exit_latency_s` — confirm − trigger (detik)

## Semantik per jalur

| Jalur | trigger | confirm | latency |
|---|---|---|---|
| TP_LIVE / TRAIL_LIVE (K30b 2-cycle) | kondisi 1st terpenuhi (disimpan di `st._live_*_trigger_ts`) | SELL | **terukur** (duga K162: bisa ~1-2 jam dgn cycle 60m) |
| K85 intra-bar (TP level/NOMFE/trail intra-bar) | = confirm = fill | idem | **"0"** |
| SL_LIVE (tanpa konfirmasi) | — | — | kosong (by-design; eksekusi langsung) |
| Bar-exit (TP/TRAIL/SL/NOMFE bar) | — | — | kosong |

Kolom kosong = jalur tak terukur (jujur kosong, bukan diisi nilai palsu — pola
entry_ctx K99). Trigger ts di-reset saat harga kembali aman (kondisi hilang →
hitung ulang dari awal).

## Implementasi

- `engine.py`: `EXIT_LATENCY_COLS` + level migrasi baru di `_journal_init`
  (aditif, atomik, baris lama di-pad kosong) + `_live_sl_exit` menyimpan
  trigger ts + jalur K85 mengisi latency "0" + shadow journal sinkron (migrasi
  + writerow 3 kolom dari `ev.ctx`).
- Rollback: kolom aditif tidak bisa "dihapus" per-flag — cukup biarkan kosong;
  jurnal tetap valid utk konsumen lama (kolom ekor).

## Bukti

- Suite penuh **1173 passed, 2 skipped** (80s) — hijau.
- Test baru `tests/test_k163_exit_latency.py` (4): migrasi aditif 34→37 dgn
  pad kosong, TP_LIVE latency 3600s terbaca, bar-exit kosong, K85 latency "0".
- Migrasi live: jurnal 27.863 baris → 37 kolom, **0 ragged**, backup
  `regime_journal.csv.bak_k163_20261111_0145`.
- Engine di-restart 01:45 (pasangan 5272→13776), banner normal.

## Selanjutnya

Tunggu 5-10 SELL baru dgn kolom terisi → hitung distribusi `exit_latency_s`
(median/p90) → keputusan K30b-aware-cycle (konfirmasi TP/trail pakai
interval-monitor, bukan cycle) kalau median latency > ~20 menit.
