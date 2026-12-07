# VONIS K114 (re-run) — Gate entry C_POSTPUMP: dump-bar & reject-window

Dibuat: 07/12/2026 · Status: **VONIS: GATE BENAR (tetap) — tidak ada perubahan gate**

## Kriteria terkunci (28/11, watchitem_k114_2811.md)
- Vonis **GATE BENAR** bila n_unik >= 20 DAN Σ PnL terblok <= 0.
- Vonis **LAYAK REVIEW** bila n_unik >= 20 DAN Σ terblok > 0 DAN OOS sendirian > 0.
- Syarat teknis: re-run WAJIB dedupe per (token, sell_ts) — bug pairing tool lama.

## Perbaikan tooling (07/12, `_k114_counterfactual.py` v2c)
Dua bug ditemukan & diperbaiki saat re-run:
1. **BUY non-C masuk daftar SELL** (branch `else`): BUY A_EARLY/D_MIGRATED
   (mis. 0xbcc08d83 BUY $100 out kosong) diperlakukan sbg "SELL +$100/+0.0%" palsu.
2. **1 BUY C di-pair >1 SELL** (kasus 0xbcc08d83 BUY 1796518105 → +$2.05 DAN
   +$5.10 D_MIGRATED). Fix: 1 BUY = 1 SELL (konsumsi FIFO, `consumed` set).
Bukti perbaikan: n evaluasi 23 (v1, dgn duplikat) → 35 posisi bersih (v4);
Σ raw v1 +$784 (dobel-hitung) → +$310 (v4). 0 duplikat (token,sell_ts) tersisa.

## Hasil v4 (07/12, jurnal penuh s/d 06/12)
| Segmen | BLOK n | Σ PnL terhindar | WR blok | LANJUT n | Σ LANJUT | WR lanjut |
|---|---|---|---|---|---|---|
| TRAIN (<10-01) | 7 | **+$15,73** | 42,9% | 7 | -$421,30 | 14,3% |
| OOS (>=10-01) | 15 | **+$293,82** | 33,3% | 6 | +$60,93 | 50,0% |
| TOTAL | 22 | **+$309,55** | 36,4% | 13 | -$360,37 | 30,8% |

- n_unik (pasangan BUY-SELL bersih) = **35 >= 20** ✓ (ambang terkunci terpenuhi)
- Σ PnL terblok = **+$310 > 0** ✗ (kriteria GATE BENAR gagal di Σ)
- OOS sendirian = **+$294 > 0** ✗ (kriteria GATE BENAR gagal di OOS)

## Vonis
Sesuai kriteria terkunci 28/11: **LAYAK REVIEW** — bukan GATE BENAR.

TAPI tiga catatan penahan sebelum longgarkan gate:
1. **Driver Σ positif = 1 winner besar** (0xcc50404b +$475, 09-17) — 36% dari total Σ.
   Tanpa dia, Σ = -$165 → gate neto menguntungkan. Konsentrasi profit tipikal
   cohort kecil, bukan bukti sistemik.
2. **Segmen blok 12/04–12/06 (0xbcc08d83, n=9)** kontribusi neto -$14 saja —
   gate menolak 9 entry micro-PnL; tidak mengubah kesimpulan.
3. **LANJUT wr OOS 50% (+$61)** vs BLOK wr OOS 33% — sinyal lemah bahwa gate
   membuang winner OOS, tapi n=6 terlalu kecil utk tindakan.

## Keputusan operator (07/12)
- **Gate K114 TETAP seperti sekarang** (tidak dilonggarkan, tidak diperketat).
- Alasan: "LAYAK REVIEW" tercapai secara teknis, tetapi semua Σ positif
  bertumpu pada 1 winner TRAIN (0xcc50404b) yang terjadi SEBELUM split OOS;
  kriteria konsistensi OOS memang > 0 tapi seluruhnya dari 2 trade (0xa5b562d1
  +$364 neto, 0xbcc08d83 -$14) — terlalu rapuh utk dasar ubah gate live.
- Langkah lanjut: re-run otomatis mingguan (cron boleh), vonis ulang saat
  n_unik >= 40 ATAU muncul >= 3 winner OOS terblok terpisah.
- Baseline terkunci v4: tabel di atas. Tool v2c = pembanding otoritatif.

## File
- Tool: `tools/_k114_counterfactual.py` (v2c)
- Output mentah: `D:/bots/_wt_check/k114_cf_v4.txt`
- Watch-item asal: `docs/watchitem_k114_2811.md`
