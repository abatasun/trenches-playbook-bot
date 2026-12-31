# PREREG K263 — Downtrend Shadow (gate entry C_POSTPUMP berbasis skor struktural)

Dibuat: 31/12/2026 · Status: PREREG (belum dievaluasi — angka di bawah HANYA untuk
deklarasi kriteria, bukan hasil) · Sumber data: `logs/regime_shadow_downtrend.jsonl`
(24.982 baris SCORE sejak ~Nov, log-only, nol efek keputusan).

## Sumber & definisi fitur (dari shadow_downtrend.py + sampel baris)
- Event `SCORE` per token per cycle (lane C_POSTPUMP dominan): s_struct, s_retrace,
  s_demand (0/1 per komponen), total `score` 0–3, plus konteks retrace_pct & holders_n.
- Baris ditulis saat token di-scan; TIDAK dipasangkan otomatis dengan outcome —
  pairing ke jurnal dilakukan di tahap evaluasi (BUY→SELL fase-2 style).

## Pertanyaan yang diuji (H1-H3, satu kandidat gate)
H1 (struktur): token yang di-BUY dengan `s_struct = 0` (struktur downtrend) punya
   outcome SELL LEBIH BURUK (median & WR & Σ USD) daripada s_struct ≥ 2.
H2 (retrace): komponen s_retrace=0 (retrace > ambang, mis. -88%) TIDAK informatif
   setelah dikontrol s_struct (uji bersama, bukan gate sendirian).
H3 (demand): s_demand=0 (holder/vol melemah) memperburuk H1 (interaksi).

## Kriteria terkunci SEBELUM evaluasi (sama disiplin dgn prereg K208)
- n ≥ 30 trade terpasang (BUY↔SELL paired via jurnal) per kelas; window ≥ 30 hari;
  konsisten dua sub-periode (split 15/15 hari).
- Gate layak promosi-OOS bila: median outcome kelas-blok < kelas-lolos **dan**
  Σ USD kelas-blok < 0 **dan** WR kelas-blok ≤ kelas-lolos − 10pp.
  Hanya 1 dari 3 → lanjut observe, bukan gate.
- Semua return NET cost 0,9% all-in (jebakan K207: gross = ilusi).
- **Anti-fixture-leak (pelajaran 31/12):** buang baris dgn token16 bukan 16-hex
  valid, symbol placeholder (P1/P2/PAIR/TEST/UNITTEST), atau backfill_method
  sintetis SEBELUM agregasi. Jumlah yang dibuang dilaporkan.
- Pairing: 1 BUY = 1 SELL (konsumsi FIFO per token, pelajaran K114-v2c).
- Angka kasar boleh diintip untuk sanity-check sinyal hidup, TIDAK untuk tuning
  ambang. Ambang dikunci di sini; kalau gagal → vonis GUGUR, bukan re-tune.

## Vonis yang mungkin
1. LOLOS → proposal gate entry C w/ s_struct (uji OOS split-waktu dulu, kanon).
2. GAGAL → retire shadow (flag off) atau lanjut observe bila sinyal borderline.

## Status eksekusi
- [ ] Pairing SCORE ↔ jurnal (fase-2 style)
- [ ] Sanity sinyal hidup (n baru 7d)
- [ ] Evaluasi H1-H3 vs kriteria
- [ ] OOS split-waktu bila lolos
