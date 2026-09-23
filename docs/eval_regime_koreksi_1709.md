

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


## K85 (18/09, keputusan user): REAL-TIME SL WATCH LOOP
- Root cause: bot hanya melihat harga saat bar 4h tertutup → intra-bar
  crash tak terlihat. 39/361 posisi (10.8%) loss melebihi SL config
  (worst: RKST -100%, MM -88.6%, 🍙 -77.3%). PnL 39 posisi: -$17.5K
  vs -$11.55K kalau SL tepat → +$5.991 terselamatkan (angka reliable).
- Analisis adil 2 arah (permintaan user): sisi profit (giveback dari
  peak) simulasi naive +$139K = OVERESTIMATE (hindsight MFE + winner
  terpotong -$453). Estimasi realistis total +$6K-15K.
- Implement: _k85_watch_loop() background daemon thread (interval 180s,
  config k85_watch_interval_s) — cek harga live HANYA open positions
  via dexscreener 1 call/token; live_px <= sl_px → SELL segera tanpa
  konfirmasi (proteksi rugi, K13 keputusan), exit_mode="k85_live",
  bypass phantom guard via k85_tracked flag + bookkeeping konsisten,
  record exit untuk K81 cooldown.
- Register/deregister posisi di _K85_OPEN saat BUY/SELL dijurnal.
- 5 regression tests. Full suite: 344 passed. Commit 4791e68.
- Regime_live restarted — [K85] thread aktif ✓.


## GATE AUDIT (18/09, permintaan user: "cek apakah gate berguna/mengganggu")
- K84: SHIT[SM] honeypot skip → harga +1200% TAPI GMGN live: can_sell=0,
  is_honeypot=true → phantom gain, gate 100% BENAR (menghindari rugi $1K).
- K81: counterfactual 6 skips — 4 BENAR (-20..-70%), 1 NETRAL, 1 SALAH
  (0x15f3d1 +39%, FP rate 17% — acceptable).
- K85/K85b: cakupan 39/39 SL violations (SL statis 16 + trailing 23).
- Gate lain (distribusi/ghost/stale 5.286 skips): tidak bisa counterfactual
  langsung — sumber playbook bab 13.
- VERDICT: semua gate berguna, tidak ada yang mengganggu material.


## PROFIT-LOCK AUDIT (18/09, permintaan user: "takut gate menahan profit")
- Sisi entry (K81/K84/K82): TIDAK menahan profit — counterfactual valid.
- Sisi exit yang menahan profit:
  1. Trailing bar-based: 54 posisi giveback >30pp (worst MFE +235% →
     exit +15%). FIX = K85b trailing live ✓ LIVE.
  2. TP fixed +40%: 3 kasus (ORBIO +194%→+13%, 0x89314d +235%→+15%,
     0x52f380 +166%→-8%), profit hilang $5.756 (MFE hindsight upper-bound).
- K86 kandidat (pasca-eval #1): kurangi/hapus TP fixed utk C_POSTPUMP,
  andalkan trailing live. TUNDA — baseline eval Senin harus stabil.


## EVAL #1 REGIME (21/09): FORMAL FAIL + DIAGNOSIS POST-GUARD
- Window 15-21/09: n=68 | WR 29.4% | PF 1.14 | PnL +$1.488
- GATE: PF 1.14 ✗ | WR 29.4% ✗ | n ✓ → TIDAK LOLOS
- Tren PF: 0.85 → 1.08 → 1.14 (perbaikan konsisten, belum cukup)
- WR 40% gate tidak cocok utk tail-hunting (struktur 30%±) — revisi gate = keputusan user

## DIAGNOSIS POST-GUARD MERAH (19-21/09, n=20, -$2.268)
- 17 exit via K85 real-time (median -15.2%), 3 timeout (-8.3%)
- Semua C_POSTPUMP; hold time median 1.3j vs pre 3.9j
- K85 exits exit cepat saat trailing trigger — posisi tidak sempat rebound
- 17/20 SELL TANPA MFE (bug: K85 exit tidak menulis mfe) → FIXED (142b5e2)
- Faktor pasar: token baru 3/hari (vs 100 di launch) — likuiditas kering
- Pre-guard 16-18/09 pembanding: n=38 +$4.820 WR 36.8% (dibantu jackpot 17/09)

## KEPUTUSAN
- Eval #2: 28/09 — window 22-28/09 post-guard murni
- Jangan panik-ubah strategi; loss leak sudah ditambal (0 violations)
- Kandidat: revisi gate WR (keputusan user), K85b tuning trailing confirm,
  K88 real-time SL mirror+sniper


## JOURNAL AUDIT (22/09, permintaan user: "cek apakah ada error")
1. Duplicates: 100 NOTE duplikat legacy era 09/01-14 (double-start pra-K71d);
   duplikat BUY/SELL = 0 → PnL aman; tidak terulang sejak 09/14.
2. Timestamp order: monoton ✓
3. BUY/SELL balance: 5 open normal + 1 phantom (0x5d2e81cb, 19 hari, dust).
4. K80: angka utama terkonfirmasi; 100 contract violations = partial exit
   (outcome dihitung vs entry pertama, usd = actual flow) → PnL akurat,
   outcome% per-baris misleading → K80b kandidat perbaikan.
5. MFE corrupt: 5 baris legacy pra-K51 (tidak pengaruhi PnL).
6. Field completeness: sempurna (0 kosong).
VERDICT: angka utama VALID 3 sumber; error semua minor/non-blocking;
journal sehat utk eval #2 28/09.


## STATUS PENUTUP SESI (23/09, keputusan user: "Oke" — freeze sampai eval #2)
- MFE fix (24bd53d) terverifikasi aktif: process restart 00:58:03 (16d
  setelah commit); bukti journal 0x51377f mfe=2.27 terisi ✓
- FREEZE Protokol: TIDAK ada perubahan engine sampai eval #2 (28/09).
  Data eval #2 = murni post-guard, semua guard aktif (K81/K82/K84/K85b).
- Desain disiapkan (dokumen saja, tanpa sentuh engine):
  K88 = real-time SL mirror+sniper; K80b = partial-exit outcome;
  K86 = TP fixed vs trailing live.
- Faktor pasar: discovery 17 token/24j (vs 100 saat launch) — jika
  lanjut, eval #2 sulit; opsi syarat pasar aktif utk gate T3 = keputusan
  user saat eval.
- NEXT: eval #2 Senin 28/09 — verdict T3 dari window 22-28/09 murni.


## KEPUTUSAN DARURAT (22/09, keputusan user: pilihan A — potong semua)
- 3 posisi sniper open dipotong di harga live (pair likuiditas terbesar):
  MONEYDOG  entry $0.0004853 → exit $0.0003937  PnL -$188.75
  CAP       entry $0.0000887 → exit $0.0000208  PnL -$765.56
  DRILL     entry $0.3735   → exit $0.1258    PnL -$663.19
  TOTAL PnL cut: -$1.617.50 (paper)
- State updated: positions kosong, closed_positions += 3 (dgn exit_reason
  'K88 manual cut').
- Alasan: posisi menggantung 8 hari tanpa SL; loss memburuk tiap hari;
  keputusan A = akui loss, fokus ke depan dgn K88 aktif.


## MIRROR REVIEW (22/09): wallet signal performance
- Mirror TIDAK punya per-posisi PnL di journal (kontrak pnl_usd=0) —
  WR/PF bot mirror tidak bisa dihitung langsung (butuh K80b-style pembukuan).
- Wallet signal performance (1.224 SELL signals, 16 wallet):
  agregat -$1.580 (-0.2%) = breakeven.
  Top: scan4-asteroid +40.9% (+$18.688), scan4-if +3.3%, scan4-fido +2.5%.
  Bottom: scan4-asi -$11.384 (vol terbesar $356K!), anon -30.9%,
  Saint_pablo123 -26.5%, HunterOnlyETH -27.5%.
- Dashboard paper: realized +$81.765, unrealized +$1.619.563 (kertas).
- Spot check 12 posisi terbaru: 3 profit, 5 loss ringan, 4 loss berat
  (-43..-88%), 3 unverifiable.
- REKOMENDASI pasca-eval: mirror selektif (hanya wallet terbukti:
  scan4-asteroid/if/fido) + K88 SL; delist wallet sinyal negatif
  (scan4-asi, anon, Saint_pablo123, HunterOnlyETH).


## RED FLAG INVESTIGASI (23/09): wallet 0x7d035446 + lpagent.io
- User lihat winrate/PF/APR besar di app.lpagent.io (platform pihak ketiga)
- On-chain Robinhood scan: 0 LP activity (Mint/IncLiq/V4 ModifyLiquidity)
  dalam 20 hari; EOA, native balance 0; ERC20 transfers = 2; swap = 0.
- lpagent.io = platform pihak ketiga tidak dikenal; portfolio page butuh
  login; API tidak bisa diverifikasi independen.
- ⚠️ RED FLAG: angka besar di platform + on-chain kosong = pola signal
  seller / potential drainer bait.
- REKOMENDASI ke user: jangan connect/approve wallet di situs tsb;
  revoke.cash kalau pernah connect; minta tx hash sebagai bukti.


## COPY-LP WALLET RANKING ATTEMPT (23/09): 9 wallet dicek
- 0x42aa1ac7, 0x88cf4a2a, 0x393c83ba, 0x76450fe6 (target config),
  0x50e8ec44, 0xb969b361, 0x500485ee, 0xc119e959, 0xe2f8fc4d
- Scan: Mint V3 owner=wallet (300K+2M blok) = 0 semua; NFPM NFT mint
  langsung ke wallet = 0 semua → LP dibuat via kontrak intermediary.
- Wallet stats: 0x50e8ec44 saldo 92.77 native (terbesar); 0xe2f8fc4d
  18.167 tx (teraktif); 0x76450fe6 15.651 tx + 2.98 native.
- Bot copy log: HANYA 0x76450fe6 pernah dicopy (416 copied/318 closed,
  success 98.3%) — 8 wallet lain tanpa data PnL.
- Kontrak tercatat config.ts: NFPM RH = 0x58daec31, PoolManager target
  copy = 0x73991a25 (owner di Mint events pool V4 WETH/USDG!).
- KESIMPULAN: ranking WR/PF/APR antar wallet butuh indexer/Plataform
  data atau paper-copy masing2. Minta screenshot PnL user utk lanjut.
