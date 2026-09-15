# K71j-2 — tx-STALE GUARD + FLYBRAIN case (15/09, commit 3c6b51c)

## Kasus nyata
Sinyal BUY FLYBRAIN (15/09 06:10) ternyata dari tx GMGN STALE:
- Journal journal-nya: BUY 11/09 (4 hari lalu) yang muncul terlambat di feed
- Verifikasi on-chain: balance insider = 0, transfer/swap 4 hari = 0 logs
- → Insider TIDAK benar-benar membeli segar; premis sinyal gugur

## Aksi
1. FLYBRAIN paper CLOSED @ $0.005792 (+1.97% — BE, untung kecil)
2. tx-stale guard di tick: tx umur >24 jam → skip sinyal (tetap
   masuk seen_tx agar tidak diproses ulang)
3. 307 tests PASS

## Lesson
GMGN activity feed TIDAK real-time — bisa delayed berhari-hari.
Sebelum open posisi: validasi timestamp tx (24 jam max).
Validasi tambahan yang bagus (opsional): eth_call balanceOf insider
untuk konfirmasi dia benar-benar pegang token.

## Status posisi sniper setelah close
- MONEYDOG (0xa8a57dc6) — open
- CAP (0xa8a57dc6) — open
- DRILL (0xff2bcd8e) — open (VALID: balance 57K nyata on-chain)
