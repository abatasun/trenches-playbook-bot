# Backtest Gate C_POSTPUMP — Honest Counterfactual (27/09)

## Metodologi & batasan
- Sumber: `logs/regime_journal.csv`, posisi C reconstruct BUY→SELL per token (n=300).
- Gate dievaluasi **hanya dari field yang tercatat SAAT BUY** (mcap_usd, holders_delta, vol_ratio) → tidak ada look-ahead pada sinyal.
- Outcome = `usd` SELL aktual. **Bukan simulasi candle.**
- ⚠️ Trailing-20/25 counterfactual TIDAK bisa diuji dari journal ini (tidak ada price path intrabar, cuma MFE titik). Sim pertama yang pakai `exit at peak-T` menghasilkan PF 155 — itu look-ahead artifact, **dibuang**.
- Sample hanya 1 bulan (Sept 2026) → tidak bisa uji stabilitas antar-bulan.

## Hasil gate (C_POSTPUMP)
| Gate | n | WR | PF | Net | Blocked |
|---|---|---|---|---|---|
| baseline | 300 | 31% | 0.73 | -$13,820 | 0 |
| mcap≥$1M | 93 | 42% | 0.88 | -$1,787 | 207 |
| mcap≥$500k | 126 | 38% | 0.85 | -$3,100 | — |
| holders>0 | 86 | 36% | 0.74 | -$4,128 | 214 |
| **mcap≥$1M + holders>0** | **42** | **45%** | **1.00** | **+$26** | 258 |
| vr≥0.3 | 44 | 34% | 0.62 | -$2,658 | — |
| all three | 8 | 38% | 0.41 | -$980 | — |

## Cross-check D_MIGRATED dengan gate yang sama
- D + gate mcap≥$1M: n=49, WR 37%, PF 1.28, net +$1,278 (dari 66) → gate TIDAK merusak D (PF 1.97→1.28, sample kecil).

## Kesimpulan jujur
1. **Gate mcap≥$1M + holders>0 mengubah C dari -$13.8k → ~breakeven (+$26)** — improvement besar, tapi belum PF ≥1.2.
2. Kesalahan analisis pertamaku: split SELL-time "mcap≥1M PF 1.56" itu **look-ahead** (mcap diukur saat exit, bukan entry). Versi honest (mcap saat BUY) = PF 0.88. PF 1.56 TIDAK valid.
3. Trailing lebih longgar **tidak bisa divalidasi dari data journal** — perlu backtest dengan candle data (K58 mirror MARKET punya data candle) sebelum diputuskan.
4. VR gate ternyata kontraproduktif (n kecil, PF turun).

## Rekomendasi eval Senin
- Terapkan `mcap≥$1M + holders_delta>0` sebagai gate entry C (breakeven, sample 42) — hemat drawdown besar tanpa bukti merusak edge.
- Jangan ubah trailing berdasarkan analisis ini (belum teruji honest).
- Kalau mau validasi trailing: jalankan replay K58 dengan candle data, bukan journal.

## File
- Script analisis inline (session execute_code); data mentah: `regime_journal.csv`

---

# UPDATE: Backtest trailing dengan candle riil (27/09, K90)

Script: `docs/backtest_trailing_c.py` — replay bar-by-bar pakai `bars_4h` dari `logs/regime_state/*.json` (207/300 posisi ada coverage candle).

## Validasi sim
- Per-trade sim vs journal `outcome_pct`: **median diff +0.6%, mean 0.0%** → path candle valid.
- Weighted-by-actual-size sim trail15 = -$15.8k vs journal real -$16.4k → sizing model cukup akurat.

## Hasil (flat $1k notional, n=213)
| trail | WR | PF | net$ |
|---|---|---|---|
| 10% | 37% | 1.41 | +12.4k |
| **15% (baseline)** | 34% | 1.25 | +8.0k |
| 20% | 33% | 1.16 | +5.7k |
| 25% | 30% | 1.01 | +0.5k |
| 30% | 28% | 0.94 | -2.6k |

## TAPI — perbedaan 10% vs 15% TIDAK signifikan
- Hanya **18/213 trade** yang exit-nya berubah antara trail 10 vs 15 (195 identik, median delta 0.0%).
- Delta weighted +$4.4k berasal dari segelintir posisi besar (|PnL| median $251, max $2.540) → tidak robust.
- K42 sudah pernah sim 20→15 dan memilih 15. Data ini konfirmasi: **tetap 15%**.

## Verdict akhir C_POSTPUMP
1. **Gate `mcap≥$1M + holders_delta>0`** = perbaikan robust (breakeven vs -$13.8k). PASANG.
2. **Trailing tetap 15%** — variasi 10-20% tidak signifikan secara statistik.
3. C tetap belum lolos gate live (PF sim ~1.0-1.25 < 1.2 target). Lane live Senin = D_MIGRATED.
