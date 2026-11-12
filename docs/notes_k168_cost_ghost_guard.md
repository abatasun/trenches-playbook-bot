# K168 (11/11) — GUARD LIQUIDITY GHOST di estimate_cost_pct (bug data-jurnal)

Ditemukan saat kuantifikasi kebocoran D (lanjutan K167): 1 baris jurnal
(0x52f380, SELL 27/10 17:34 UTC, TRAIL_LIVE) punya **exit_cost_pct=1752,89%**.

## Akar

`estimate_cost_pct(usd, liq) = 0.3 + usd/liq*100`. Snapshot `liquidity_usd`
di jalur exit K85 sesaat bernilai ~**$54** padahal `liq_history` state stabil
$102–106k (ghost/stale snapshot). Proceeds $946 → impact = 946/54×100 = 1752%
→ xc meledak → **bias pnl_net ≈ +$935** (baris ini dulu membuat Σ net lane D
TRAIL_LIVE tampak −1.763pp; angka bruto sebenarnya hanya −$343).

## Fix (1 fungsi, nol efek keputusan)

- `estimate_cost_pct`: bila `impact > 100%` (biaya exit > nilai proses =
  mustahil utk estimasi wajar) → snapshot invalid → **1.8%** (fee 0.3 + slip
  1.5, lantai exit). Formula lain tak berubah; liq<=0 tetap 0.3 (lama).
- Instrumen saja — kolom jurnal/analisis, tidak menyentuh keputusan BUY/SELL.

## Bukti

- Test baru `tests/test_k168_cost_ghost_guard.py` (4): formula normal tetap,
  liq 0/None tetap, ghost capped 1.8 (kasus riil 946/54), ambang tepat 100%,
  NaN-safe. Suite **1192 passed, 2 skipped** (dari 1188 → +4).
- Backup `engine.py.bak_k168_20261111_0332`, restart 03:32:31 census normal,
  banner OK.

## Rekonsiliasi angka 30h (kini bersih, bruto kolom usd = ground truth)

- D_MIGRATED 30h: **−$1.202 bruto** (bar 27: −$1.449 | TRAIL_LIVE 21: −$343 |
  TRAIL 10: +$76 | TP 3: +$514).
- Semua regime 30h: **−$3.789 bruto** (C −$1.435, D −$1.202, DEAD −$965,
  B −$206, A +$19).
- Baris kontaminan hanya 1 sepanjang sejarah (cost>50%: n=1). Sidecar
  corrections TIDAK menjangkau kolom cost → guard engine kini cegah berulang.

## Catatan analisis lanjutan (untuk K-next, belum tindakan)

- 13 TRAIL_LIVE D sempat hijau (MFE≥2) → Σ bruto −$343 tapi median −2,3%:
  trail 10% ikut turun dari peak rendah (posisi untung tipis terpotong).
- 8 lahir-merah (MFE<2) med −12,8% net: kandidat cap lahir-merah −5%
  (hindsight +64pp/30h — batas atas, perlu OOS sebelum dipasang).
- D gabungan tetap lane terburuk; B_MOMENTUM −$206 kecil; C −$1.435.
