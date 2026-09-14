# Playbook PDF vs Bot — Cocok-celkan Ulang (31/08)

Sumber: The Trenches Playbook (mage, 22 hal) + Wallet Intelligence (mage).
File asli sudah tidak ada di disk; ringkasan analisis dari session history
(@session:default/20260826_155425_2832dbda) dipetakan ulang ke bot SEKARANG.

## A. 9/9 Konsep inti playbook TERVERIFIKASI di kode (31/08)
| Bab | Konsep | Status | Kode |
|---|---|---|---|
| 21 | Observe 50-100 pool | ✓ | 68 SOL + 42 RH CSV |
| 13 | Classify 3 dip | ✓ | DISTRIBUTING + DEAD states |
| 23 | Flowchart lengkap | ✓ | state machine 8 states |
| 15 | Risk checklist | ✓ + DIPERKAYA | _risk_checklist + GMGN enrichment |
| 22 | Expectancy | ✓ | trenches_monitor |
| 9-10 | Wallet intel | ✓ + DIPERKAYA | holder collapse + GMGN dev/holders |
| — | Distribution AVOID | ✓ | dist_reject_bars |
| — | Paper dulu | ✓ | 24/7 paper |
| — | Journal→Backtest | ✓ | live_journal + backtest-csv |

## B. MENCELENG — 2 temuan (fixed 31/08):
1. **Gate umur bocor**: max_token_age_s hanya cek umur DATA CSV, bukan umur pool
   sesungguhnya → 14 pool tua/major (TRUMP $2.5B FDV, umur 1.5 thn) masuk watchlist
   dan TRUMP dapat ENTRY_1 ($600 @ $2.584).
   FIX: MarketSnapshot.pool_created_ts + qualify gate cek umur pool > 3× max_token_age_s
   → tolak. Regression test: test_pool_age_gate.py (3 test).
2. **KARNE tidak membedakan trench-relevant vs major pool** — TRUMP 4/5 NORMAL.
   Fix #1 menyelesaikan akarnya (pool tua tidak pernah sampai KARNE).

## C. SESUAI PLAYBOOK TAPI DATA MENUNGGU:
- min_checklist_score=2: PDEX (3/4) sekarang -20% (belum SL) — data menunggu
- Smartmoney fase-aware: butuh n>=100
- GMGN enrichment: baru aktif — KARNE skor berikutnya akan lebih informatif

## D. DI LUAR PLAYBOOK (diputuskan user, tetap):
- LP Yield Bot (strategi berbeda, bukan trenches)
- WIF manual watch (bypass playbook, paper only)
- Smartmoney fase-aware study (observasional)


## E. KEPUTUSAN USER (31/08): posisi TRUMP = (a) biarkan berjalan + label invalid
- Entry $600 @ $2.584 tetap berjalan sampai TP/SL terpicu (data berguna utk manajemen risiko)
- Journal + state ditandai 'invalid_entry' — evaluasi edge trenches MENGECUALIKAN posisi ini
- Pool-age gate baru mencegah entry seperti ini terulang
