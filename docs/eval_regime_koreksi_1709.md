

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
