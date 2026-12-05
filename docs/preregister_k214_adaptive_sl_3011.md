# PREREGISTER K214 — Adaptive SL Dinamis + Emergency Exit Distribusi (Shadow)

Dibuat: 30/11/2026 22:xx WIB · Status: TERPASANG log-only, nol gate
Sumber ide: share ChatGPT `6b0c7977` (Adaptive Exit Engine, bagian **SL adaptif
+ emergency exit**) — sisa resep yang BELUM teruji. TP ladder 10/18/30 dari
share yang sama SUDAH divonis K211 (30/11): **TOLAK utk RH** (trail murni
menang OOS konsisten, p≤0,049), SOL observe — jadi TIDAK diuji ulang di sini.

## Hipotesis (H1)
SL yang mengencang mengikuti tekanan distribusi (bs ratio turun, whale top-10
keluar) menghasilkan exit-lag lebih kecil daripada SL statis −15%/−20% live:
median & Σ `cf_delta_pp` > 0 vs outcome nyata, terutama pada posisi yang
never-went (MFE<5%).

## Aturan (dikunci sebelum data, titik awal uji — bukan angka final)
| # | Trigger | Kondisi (berurutan, whale dulu = override) | Would exit |
|---|---------|--------------------------------------------|-----------|
| T4 | would_exit_dist | whale_exit (Δtop10 ≤ −5pp) **dan** bs < 0,65 | harga kondisi terlihat |
| T3 | would_sl_whale | whale_exit dan pnl_net ≤ −2% | −2% (level dari entry) |
| T2 | would_sl_press | bs < 0,8 dan pnl_net ≤ −3% | −3% |
| T1 | would_sl_weak | skor < 40 dan pnl_net ≤ −5% | −5% |
| T5 | would_tp_weakmom | skor ≥ 80 dan pnl_bruto ≥ +30% | harga kondisi terlihat |

- Skor 0-100 bobot share: volume ratio 20 · holders 15 · bs 25 · whale 25 ·
  exhaustion 15. Whale_exit mematok TOTAL skor ≤ 19 (risk override).
- pnl_net = pnl_bruto − 0,9% (biaya satu sisi, konsisten K208/K211).
- Coverage jujur per baris (`cov`): komponen tanpa data = 0 poin, whale tanpa
  snapshot = cov false. Whale data datang bertahap (cache K212 TTL 6j).
- Konvensi fill: T1-T3 = level harga tetap (dipicu tick live, fill di level);
  T4/T5 = fill di harga kondisi terlihat (konvensi K211 fill=close).
- Dedupe 1x per fase per posisi; state in-memory (reset saat respawn — umur
  antar-respawn tidak dihitung, catat gap respawn saat analisis).

## Vonis (standar sama dgn K134/K193/K204/K208)
- Tunggu **n ≥ 30 baris `close` ber-cf** per repo, split waktu 15/15.
- Flip live HANYA bila: (a) median & Σ cf_delta_pp > 0 di TRAIN **dan** OOS,
  (b) konsisten juga pada sub-kelompok never-went, (c) coverage komponen
  cukup (bs ≥ 80% baris; whale dilaporkan terpisah sesuai cov-nya).
- Jangan flip dari simulasi saja; jangan flip bila hanya T5 (TP kuat) yang
  menang — fokus vonis = kelompok SL (T1-T4).
- Eksisting: NOL perubahan live. Rollback 1 flag:
  `adaptive_exit_shadow_enabled=False` + restart.

## Bedanya dgn K204 (jangan tertukar)
- K204: TP/SL statis +10%/−15% khusus C_POSTPUMP — murni harga, masih jalan.
- K214: SL mengencang oleh kondisi orderflow/whale, SEMUA regime posisi nyata.
- K208: entry-only; datanya di-REUSE (bs/exhaustion) tapi tidak diubah.
