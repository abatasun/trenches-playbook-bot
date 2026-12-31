# P2 — A/B trailing 15% vs 20% (path sama, OOS split waktu)

Tanggal: 09/10/2026 · Alat: `tools/trail_ab_replay.py` (baru) · Tes: `tests/test_trail_ab_replay.py` 5/5 PASS
Jurnal: `logs/regime_journal.csv` (sidecar-aware, 6 baris koreksi difilter) · Path: `logs/regime_state/*.json` `bars_4h`

## Metode
Pair BUY→SELL LIFO per `token[:16]`. Untuk tiap pasangan yang punya bar penutup:
replay **dua aturan pada path bar yang SAMA** (causal: bar ts ≥ entry ts, peak hanya dari bar ≤ i,
fill di level, overlap TP +40% dihitung). Bukan membandingkan populasi tag 15% vs 20% (itu
confounded oleh seleksi). Split OOS default 2026-10-01.

## Cakupan
Sample 142 pasangan; dilewati: `bar tak layak` 266 (state hilang/skala mismatch), `tanpa state/harga` 40, `dikoreksi sidecar` 6.

## Hasil
| Window | n | Σ aktual | trail 15% | trail 20% | Δ(20−15) | menang15 | menang20 |
|---|---|---|---|---|---|---|---|
| Sep | 114 | −$1.446,6 | $+6.786,5 | $+2.863,0 | −$3.923,5 | 71 | 1 |
| Okt | 28 | −$1.013,2 | $+132,2 | −$86,8 | −$219,0 | 14 | 3 |
| ALL | 142 | −$2.459,8 | $+6.918,6 | $+2.776,1 | −$4.142,5 | 85 | 4 |

Per regime (paired sign-test satu sisi):
- C_POSTPUMP Sep n=94: Δ −$3.190,8, **p<0,001**
- C_POSTPUMP Okt n=3: Δ −$105,1, p=0,250
- D_MIGRATED Sep n=7: Δ −$375,4, **p=0,008**
- D_MIGRATED Okt n=23: Δ −$63,9, **p=0,029**
- DEAD Sep n=9: Δ −$357,3, **p=0,016**
- B_MOMENTUM Sep n=4: Δ $0 (identik)

## Kesimpulan
1. **Arah lolos OOS**: trailing 15% ≥ 20% di **kedua** window (Sep & Okt) dan di **semua** regime. 85 vs 4 flip.
2. **Kesimpulan lama ("20% lebih baik": −8.982 vs +3.959) = artefak seleksi** — 86 posisi yang kena trail 20% memang peak-nya lebih tinggi. Bila aturan dipertukarkan pada path yang sama, 15% menang.
3. **`d_trail_pct = 20.0` (D_MIGRATED) kandidat kuat turun ke 15** (`c_trail_pct` sudah 15 sejak K42): D menang 15% di Sep (p=0,008) & Okt (p=0,029).

## Caveat (WAJIB dibaca sebelum pakai angkanya)
- Σ replay **optimistis**: peak dari bar **high** (wick ikut masuk), fill tepat di level, tanpa SL/timeout/gap. **Hanya arah yang dipakai, bukan proyeksi $.** Δ Σ aktual (−2.459,8) vs replay (+6.918,6) membuktikan ada kebocoran exit lain (cut-loss/K85/SL) di luar cakupan model.
- Bar 4h kasar; tak ada path intrabar. Cakupan 142/454 SELL (31%).

## APPLIED 09/10 (gas d15)
- Patch: `src/regime/config.py:71` `d_trail_pct: 20.0 → 15.0` (+ docstring `strategies_bd.py`); backup `src/regime/config.py.bak_20261009_p2_dtrail`.
- Tes baru `tests/test_p2_d_trail_pct.py` 3/3 (nilai config + exit `trailing 15% dari peak` pada retrace 17% + diskriminator: 20% TIDAK exit di path yang sama). Suite penuh **492 passed / 2 skipped**.
- Restart engine 09/10 ~18:02:45: kill child 11488 → shim 9032 (loop `RUN_REGIME.bat` pid 11384 respawn) → chain baru **10692 → 11548**. Verifikasi: `d_trail_pct = 15.0` dari venv live, 22/22 posisi masih ada di state, restore berjalan per token, 0 error sejak start.
