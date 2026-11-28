# WATCH-ITEM DUMP-GATE PER-REGIME (K197, 28/11/2026)

## Status: PANTAU — dump-gate TETAP untuk semua regime. Vonis ulang saat n B_MOMENTUM bertambah.

## Latar
Pertanyaan operator 28/11: "apakah perlu dump-gate dimatikan dulu agar data
cohort terkumpul cepat?" Jawaban analitik: TIDAK — dan counterfactual yang
sudah jalan sejak K148 (regime_shadow_mkt_blocked.jsonl, "MKT" di
tools/shadow_blocked_report.py) memberi bukti per-regime.

## Bukti 28/11 (T+24, outcome = close bar 4h pertama >= blok+24j; lower-bound)
Sumber: 632 baris MKT blocked (C 156 / B 192 / D 284), entry_px & liq tersedia.

| regime | n terukur | avg | median | naik/turun | vonis |
|---|---|---|---|---|---|
| C_POSTPUMP | 97 | −14,8% | −30,1% | 32/65 | BENAR KUAT |
| D_MIGRATED | 233 | −4,9% | −6,6% | 67/166 | BENAR |
| B_MOMENTUM | 133 | +12,0% | −0,9% | 59/74 | AMBIGU — watch |

Konteks gabungan (report MKT): T+24 avg −3,7% GATE BENAR; OOS +1,6% ⚠️ tanda
beda / sampel kurang. T+72 makin negatif.

## Kriteria vonis ulang (terkunci sekarang, 28/11)
1. Baseline: angka tabel atas terkunci (hitung ulang dari jsonl, dedupe per
   token16+ts; jangan campur snapshot duplikat per jam).
2. **Vonis PELEPASAN-PARSIAL kandidat** bila: n B_MOMENTUM terukur >= 40 DAN
   median B tetap di atas −2% DAN median C tetap <= −10% DAN OOS B konsisten
   positif-arah → barunya buat pre-register "dump-gate hanya C/D" (aktivasi
   tetap keputusan operator).
3. **Vonis GATE BENAR SEMUA** bila: median B turun <= −5% saat n>=40 → item
   ditutup, dump-gate permanen semua regime.
4. Dilarang mematikan dump-gate untuk "mempercepat data cohort": bukti 28/11
   menunjukkan (a) cohort TR8/BE-stop terblok dominan floor+vol-gate, bukan
   dump; (b) entry near-dump era param sekarang (Okt-Nov) Σ −$127 / 5 posisi
   = tanpa edge; kesan near-dump profit (+$4.265) adalah artefak Sep era lama.

## Catatan teknis
- Entry near-dump vs far-damp diperiksa via jurnal: blok-dump ts ±1 jam dari
  BUY. Hasil gabungan menyesatkan (Simpson): Sep 11 posisi +$4.392 vs
  far-dump −$19.494; Okt-Nov near-dump 5 posisi −$127.
- Per-regime breakdown dihitung manual 28/11 dari jsonl + bars_4h state
  (skrip ad-hoc); blocked report gabungan sudah otomatis, breakdown per-regime
  belum — re-run manual pola sama saat n bertambah.
