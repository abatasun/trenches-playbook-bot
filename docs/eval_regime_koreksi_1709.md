

## KOREKSI ANALISIS REGIME (17/09) — hasil verifikasi ulang user-requested
BUG ANALISIS: kolom 'usd' pada SELL journal = PnL dolar SIGNED (dari modal $1000),
BUKAN modal. Analisis pertama mengalikan outcome% × usd → PnL ter-inflasi ~100x.

ANGKA BENAR (verifikasi: implied capital median = $1000):
- 7 hari K71c: n=96, WR=30.2% (29W/67L), PF=1.08, PnL=+$1.484
- PF tanpa 2 winner teratas: 0.67 (PnL -$5.829) — SANGAT jackpot-dependent
- ERA-GATE 12/09+: n=86, WR=30.2%, PF=1.13, PnL=+$2.067; tanpa 2 top: PF 0.68

vs GATE T3: n ✓ | WR 30.2%<40% ✗ | PF 1.08<1.2 ✗ (dgn jackpot)
→ Kinerja: break-even minus, jackpot-dependent. Batch K71c memperbaiki
  (PF 0.85→1.08) tapi belum profitable tanpa jackpot.
→ Eval #2 Senin kemungkinan FAIL → T3 jeda sesuai protokol.
LESSON: selalu verifikasi satuan kolom journal sebelum agregasi.


## K81 (18/09, keputusan user): GLOBAL RE-ENTRY COOLDOWN 24j semua regime
- Bukti backtest journal: token single-trade (58) = +$3.264 PROFITABLE;
  token multi-trade (107) = -$3.119 RUGI. Re-entry = sumber rugi terbesar.
- Top re-entry losers: DOGE-1 5x -$1.376, VLR 4x -$1.156, 0x1cdb28 3x -$1.093
- Implement: _apply_global_reentry_gate() di engine.py — blok BUY pada token
  yang exit (profit ATAU minus) < 24 jam. Beda dgn K11 (D-only, minus-only).
- 7 regression tests (tests/test_k81_global_reentry.py) — passed.
- Full suite: 322 passed. Commit a201a75. Regime_live restarted via watchdog.
- EVAL CYCLE RESET (keputusan user): 21/09 = eval#1 baru, 28/09 = eval#2 baru
  → T3 keputusan dari 2 eval baru dgn K81 aktif.
- Estimasi dampak: PnL +$145 → +$3.264 (hanya dgn 1 aturan cooldown).


## K84 (18/09, keputusan user): GMGN SECURITY GATE — playbook risk filter #3/#5
- Implement: _apply_gmgn_security_gate() di engine.py — hook SEBELUM K81 gate.
- Filter: honeypot / rug_ratio>0.3 / top10_holder_rate>0.6 / bundler_rate>0.3
  / sell_tax>0.10 → NOTE SKIP entry (dengan alasan spesifik di journal).
- Fail-open: GMGN tidak tersedia/data None → gate lewati (jangan matikan bot).
- Cache 24j per token (hemat kuota gmgn-cli).
- 9 regression tests passed. Full suite: 339 passed. Commit 3f6d500.
- Regime_live restarted (watchdog) — K84 LIVE.
- Basis: playbook risk filter #3 (top-10 concentration) & #5 (bundled supply)
  — jawaban pola 12 rugi total -90..-100% journal.
- NOTE: chain mapping utk GMGN CLI: robinhood chain mungkin perlu verifikasi
  parameter chain (default 'robinhood' — kalau GMGN tidak support, gate fail-open).
