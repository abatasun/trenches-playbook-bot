# WATCH-ITEM K114 — gate entry C_POSTPUMP mungkin menolak winner (28/11/2026)

## Status: **DIVONIS ULANG 07/12 → GATE TETAP** (lihat `docs/vonis_k114_rerun_0712.md`).
Tool v2c (pairing fix) = pembanding otoritatif; re-run mingguan, vonis ulang
saat n_unik >= 40 ATAU >= 3 winner OOS terblok terpisah.

## Temuan 28/11 (counterfactual read-only, `tools/_k114_counterfactual.py`)
- Cohort: 26 BUY C_POSTPUMP (>=10 bar pre-entry + SELL pairing).
- 11 posisi unik terblok K114 (setelah koreksi dobel-pairing manual — tool lama
  memasangkan 1 SELL ke 2 BUY utk 0xcc50404b):
  - Σ PnL trade terblok **+$329** (WR 4/11) → gate membuang profit netto.
  - Trade yang DILANJUTKAN: TRAIN wr 12,5% (Σ -$529) · OOS wr 50% (Σ +$61).
- Winner terbesar yang nyaris terblok: **+$475** (09/17, TP+40%) dan **+$414**
  (10/28) — keduanya ditolak oleh "reject-window 4-6/6" / "dump-bar segar"
  yang ternyata false alarm.
- 5 loser terblok (Σ -$1.064) membuktikan gate tidak bodoh secara struktural.

## Kriteria vonis ulang (terkunci sekarang, 28/11)
1. Re-run `tools/_k114_counterfactual.py` tiap n bertambah (cron mingguan boleh).
2. Baseline: 11 posisi unik, Σ +$329, WR 4/11 (tabel di atas = baseline terkunci).
3. **Vonis LAYAK REVIEW** bila: n_unik >= 20 DAN Σ PnL terblok masih > 0 DAN
   OOS (>=10-01) sendirian juga Σ > 0 (tanda konsisten).
4. **Vonis GATE BENAR** bila: n_unik >= 20 DAN Σ PnL terblok <= 0 → gate tetap,
   temuan ini dianggap noise cohort kecil.
5. Bila LAYAK REVIEW: JANGAN langsung longgarkan — buat pre-register pelepasan
   (kandidat: reject-window butuh 5/6 bukan 4/6, atau dump-bar window 8j → 4j)
   lalu uji OOS split-waktu pada data terbaru sebelum keputusan operator.
6. Selama menunggu: gate K114 TIDAK disentuh (n=11 terlalu kecil; bahaya
   overfit kebalikan).

## Catatan teknis (utk re-run berikutnya)
- Tool `_k114_counterfactual.py` punya bug pairing: 1 SELL bisa terpasang ke
  beberapa BUY token sama (kasus 0xcc50404b → +$475 dihitung 2x). Re-run WAJIB
  dedupe per (token, sell_ts) sebelum menjumlah. Koreksi manual 28/11: 12 baris
  → 11 posisi unik, Σ +$804 → +$329.
- Coverage: hanya BUY dgn >=10 bar pre-entry + SELL pairing (26 dari 585 BUY).
- File hasil mentah: `D:/bots/_wt_check/k114_cf_out.txt`.
