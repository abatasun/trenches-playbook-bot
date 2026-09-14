# Smart Money Study — Redesign Fase-Aware (2026-08-30)

## Latar
Eval lama (baseline matched T0): SM feed "beli sekarang" → median -47.3%, win 5/67.
Verdict definitif: MENGEKOR beli smart money dalam hitungan menit = TIDAK ADA EDGE.
Akar masalah: T0 = harga saat euforia pump (semua lag_min 0-1m) → seleksi terbalik,
mengukur reversi mean dari puncak aktivitas, bukan kualitas sinyal SM.
Baseline tidak matched karakteristik (watchlist tua vs token sedang hot, overlap 3/77).

## Desain baru (--eval-absorb)
- T0 = bar 1H pertama yang memenuhi pola absorb: peak 24-bar pertama → retrace >=30%
  → 8 bar tanpa new low (dihitung dari OHLCV Birdeye per token, bukan state machine —
  supaya semua token SM bisa diukur tanpa menunggu masuk watchlist).
- Return 24h & 48h dari T0 absorb.
- Snapshot side TIDAK berubah (cron tetap 6 jam).

## Hasil pertama (n kecil, 77 token unik)
- Pola absorb terbentuk: 4 dari 77 (73 belum — token masih muda / window 7 hari OHLCV)
- Return 24h dari T0 absorb: median +258.2% (n=3, win 2/3)
- Return 48h: median +530.4% (n=3, win 3/3)
- PENTING: n terlalu kecil untuk verdict. n>=100 = kriteria sah.

## Ekspektasi throughput
- 77 token unik per ~37 jam snapshot; ~4 snapshot/hari dari cron.
- Pola absorb butuh umur candle cukup (peak+retrace+8 bar) → konversi meningkat seiring waktu.
- Estimasi n=100 dalam 1-2 minggu.

## Kriteria keputusan (tetap)
- Median 24h/48h dari T0 absorb POSITIF dengan n>=100 → naikkan gmgn_min_smart_degens
- Tetap negatif/flat → matikan layer SM permanen, hemat kuota GMGN.
