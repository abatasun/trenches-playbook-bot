# K72b — ANALISIS TP/SL ADAPTIF vs KONDISI PASAR (15/09)

## Pertanyaan
Jika TP/SL entry/exit regime disesuaikan kondisi pasar volatil & ranging
— apakah lebih profitable?

## Data (327 SELL, unit-sanity applied)

### 1. Trailing adaptif (K68, coded flag OFF)
- 152 posisi fast-pump (peak ≤2 bar, MFE≥30%)
- Baseline trail 15%: +$32.249
- Trail 8% fast-pump: +$42.487 (konservatif, 60% MFE recovery)
- Optimistis: +$46.753 (85%)
- → potensi +$10-14K per periode

### 2. SL -25% (K71c, AKTIF)
- 91 exit loss ≤-25% = -$40.311
- SL -25% menahan ideal +$17.5K, realistis ~+$11.4K (slip/gap)
- Status: sudah jalan, hasil terukur di eval#2

### 3. Ranging market — filter, bukan TP/SL
- D_MIGRATED +$5.1K | C_POSTPUMP -$12.9K | B_MOM -$4.9K
- Distribusi filter menahan 130 entry ranging (semua akan rugi -20..-90%)
- → Ranging = JANGAN ENTRY (sudah jalan), bukan TP/SL adaptif

## Sintesis adaptif optimal
- Volatil/trending (distribution): entry ditolak ✓ jalan
- Tren sehat: TP lebar (trail 15%), SL -25% ✓ jalan
- Fast-pump: trail agresif 8% (K68) ⏸ flag OFF
- Ranging: no entry ✓ jalan

## Catatan jujur
1. Angka adaptif = estimasi MFE terbuang, bukan backtest bar-level
2. Overfitting risk — prinsip K52 satu batch per eval
3. Prioritas: (1) no-entry ranging ✓ (2) SL ketat ✓ (3) K68 flip-on
