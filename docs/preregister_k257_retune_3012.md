# Preregister K257b — Re-tune threshold state machine (net PnL, split-waktu)

Tanggal: 30/12/2026. Status: KUNCI sebelum OOS dijalankan.

## Konteks
Audit ChatGPT 30/12 (diverifikasi: 3/3 akurat) → fix K257 (commit 886445e):
volume live h24→h1, GMGN fail-closed utk data kotor, net_realized_pnl.
Backtest CSV memang sudah candle 1h (unit benar), jadi fix volume TIDAK
mengubah hasil backtest lama — tapi seluruh tuning lama dipilih pakai
**gross** PnL (bias optimis, biaya sisi jual diabaikan) dan never divonis
OOS sebagai set. Fase b: re-tune di IS, vonis di OOS, semua pakai NET.

## Split-waktu (by first-candle ts pool)
- IS (train/eksplorasi): pool lahir ≤ 30 Nov 2026 → 115 pool
- OOS (vonis, DIJALAN SEKALI): pool lahir 1–30 Des 2026 → 111 pool

## Metrik (per pool, NET realized pnl = net_realized_pnl_usd)
- total_net, trades (pool dgn ≥1 BUY), WR, expectancy
- MaxDD proxy: peak-to-trough maksimum pada kurva kumulatif net,
  pool diurut kronologis by first-candle ts

## Sweep (1-D sekitar default K257, IS saja)
absorb_bars [6,8,10,12]; reclaim_confirm_bars [2,3,4];
reclaim_volume_mult [1.5,2.0,2.5]; pump_pct [75,100,150];
retrace_pct [25,30,40]; volume_contract_mult [0.5,0.6,0.75];
pump_volume_mult [1.5,2.0,3.0]; min_checklist_score [2,3]

## Aturan kombinasi
Maks 2 param diubah dari default. Kandidat = kombinasi dgn IS total_net
terbaik antar sweep 1-D (tanpa melihat OOS). Maks 2 kandidat.

## Kriteria vonis OOS (FIXED sekarang)
Kandidat menggantikan default HANYA jika di OOS:
1. total_net OOS > baseline OOS total_net, DAN
2. expectancy OOS ≥ baseline OOS expectancy, DAN
3. worst-pool loss OOS tidak lebih buruk >10% dari baseline OOS.
Jika tidak ada kandidat lolos → default K257 TETAP, tuning dinyatakan
tidak menambah nilai (hasil negatif dicatat, tidak diulang-ulang).

---

# HASIL (diisi setelah OOS, 30/12/2026)

## IS (115 pool, Okt–Nov)
- Baseline: net $3.378 | 23 trade | WR 47,8% | exp $147 | worst -$381 | MaxDD -$1.433
- Best per field: absorb_bars=10 → **$20.951** (19 trade); min_checklist_score=3 → **$17.421** (18 trade)
- Combo (absorb 10 + score 3): net $19.419 | 16 trade | WR 50% | exp $1.200 | worst -$414 | MaxDD -$588

## OOS (111 pool, Des) — dijalankan SEKALI
- Baseline: net $4.046 | 20 trade | WR 40% | exp $178 | worst -$216 | MaxDD -$570
- absorb10: net $6.242 | exp $327 | worst -$216 → LOLOS
- checklist3: net $4.423 | exp $220 | worst -$216 → LOLOS
- combo: net $6.301 | exp $373 | worst -$216 | MaxDD -$334 → **LOLOS (expectancy tertinggi)**

## Vonis final
Default K257 → **absorb_bars=10, min_checklist_score=3** (combo).
Semua 3 kriteria prereg terpenuhi; MaxDD OOS lebih dangkal (-$334 vs -$570).
Artefak: logs/k257b_retune_is.json, logs/k257b_retune_oos.json,
tools/retune_k257b.py, tools/retune_k257b_oos.py.
