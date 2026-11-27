# K190 — Pre-registrasi: syarat histori minimum sebelum ENTRY_1

**Tanggal kunci**: 27/11/2026, sebelum verdict diambil.
**Harness**: `tools/minbar_ab_replay.py` (read-only, stdlib + `src/trenches`).
**Lane live TIDAK diubah** oleh dokumen ini.

## Latar
27/11 K1 paper membuka posisi di pool yang hanya punya **17 bar** historis
(`6h2yPTQ4Ca`, modal $400). Mesin tetap mengklasifikasi pump/retrace/reclaim
dengan histori setipis itu. Pertanyaan: apakah entry di pool berhistori tipis
sistematis lebih buruk?

## Arm (dikunci)
| Arm | Aturan | Catatan |
|-----|--------|---------|
| A | `min_bars=0` | perilaku live sekarang |
| B | `min_bars=60` | tunggu 60 bar (≈60 jam pada TF 1h) sebelum mengawasi |
| C | `min_bars=150` | sama, 150 bar |

Semantik gate: mesin **mulai mengamati** setelah `min_bars` ada. Memblokir
event beli saja tidak sah — state machine sudah transisi dan setup menjadi
"terpakai" tanpa posisi (kesalahan ini ditemukan dan diperbaiki saat K190).

## Data & metode
- Universe: `data/pools/*.csv` (hasil collector GMGN). Semua CSV yang lolos
  `--min-bars-data 30`.
- Path bar identik antar-arm; hanya titik mulai pengamatan berbeda.
- Modal per pool $1.000; alokasi tranche mengikuti `TrenchesConfig.alloc_frac`
  (0,40/0,30/0,30); biaya jual 1% (konservatif).
- Likuiditas di-replay **konstan $50.000** (CSV tidak menyimpan liq per bar) →
  gate likuiditas dianggap lolos. Ini **limitasi**, dicatat agar tidak
  ditafsirkan sebagai bukti gate liq tidak penting.
- Posisi yang belum exit di-mark ke close bar terakhir (MTM).
- Metrik pool-level: WR, PF, PnL total.

## Aturan keputusan (dikunci sebelum lihat hasil)
1. Split waktu: **TRAIN < 2026-11-15**, **TEST ≥ 2026-11-15**.
2. Verdict hanya boleh diambil bila **n ≥ 20 entry per arm di segmen TEST**.
   Kalau kurang → status wajib ditulis **"BELUM CUKUP"**, dilarang menyimpulkan
   arah (menang/kalah).
3. B (atau C) dinyatakan lebih baik hanya bila di TEST: `PF_B > PF_A` **dan**
   `WR_B ≥ WR_A − 5pp` **dan** `PnL_B > PnL_A`. Kalau hanya satu syarat lolos →
   status "TIDAK KONKLUSIF".
4. Kalau A lebih baik atau tidak konklusif → **tidak ada perubahan live**.

## Hasil run pertama (27/11, 16 CSV, dicatat apa adanya)
```
arm/seg      pools entries      pnl      WR      PF
0/TRAIN         1       1   +469.48  100.0% 999.00
0/TEST          4       9   +707.23   50.0%   4.85
60/TRAIN        2       2     -1.84   50.0%   0.99
60/TEST         0       0     +0.00    0.0%   0.00
150/ALL         0       0     +0.00    0.0%   0.00
```
**Status: BELUM CUKUP** — n=9 di TEST (butuh ≥20), dan universe masih hasil
filter "kandidat reclaim" dari trending → ada selection bias. Angka PF 4,85
**tidak boleh** dikutip sebagai bukti edge.

## Konsekuensi kalau B menang nanti
Patch `tools/live_paper.py` + collector: tolak pool dengan `len(bars) < 60`
sebelum masuk rotasi, tambah test, lalu K1 paper dijalankan ulang dengan modal
bersih. Sampai itu terjadi, lane live tetap seperti sekarang.
