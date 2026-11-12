# K161 — Replay counterfactual "circuit breaker meta" (10/11)

Ide (usulan sendiri, 10/11): kalau realized PnL trailing-30d < -$3.000 saat
BUY, kurangi sizing tier 50%; reaktivasi saat trailing > -$2.000 (histeresis).

## Metode

- FIFO pairing BUY↔SELL per token (582 BUY, 31/08–08/11, net as-is -$8.427).
- `trailing30(t)` dihitung HANYA dari SELL yang ts-nya <= t (no look-ahead).
- Asumsi: signal tidak berubah, hanya size dikali mult (valid utk paper).

## Hasil

| Varian | Net | Delta vs as-is |
|---|---|---|
| as-is | -$8.427 | — |
| T=-2.000, 50% | -$8.727 | **-$300** |
| T=-3.000, 50% | -$12.010 | **-$3.583** |
| T=-4.000, 50% | -$13.444 | **-$5.017** |

## Robustness check — HASIL FLIP

Kelas `trailing<=-3k` saat BUY: **+$7.173** (n=212) — lebih BAIK dari kelas
sehat -$15.678 (n=359; WR 34% vs 31% = mean-reversion).

Tapi 3 baris outlier mendominasi: fable +586% (+$5.863), 0xdf09ed +477%
(+$4.773), 0x50d812 +254% (+$2.540) — semua era flat $1.000 pra-K104.

Filter |pct|>=100 (buang outlier): kelas trailing<=-3k berbalik **-$6.004**
(n=209) → breaker berbalik "menguntungkan" +$5.048..+$7.725.

## Verdict: TOLAK

Kesimpulan breaker tergantung pada 3 baris outlier → sign-flip = gagal
robustness (disiplin yang sama dgn tolakan mcap-filter di journal-entry-mcap-oos).
Additionally: trailing PnL buruk saat entry JUSTRU korelasi dgn outcome lebih
baik (beli saat harga sudah di bawah) — breaker memotong justru kelas mean-reversion.

Pelajaran: usulan intuitif saya tahan dulu, replay dulu. Ini contoh sukses
protokol "replay sebelum implementasi".

## Catatan teknis

- usd besar (5.863) valid: era pre-K104 flat $1.000 tanpa cap tier, bukan bug jurnal.
- simulasi dengan & tanpa outlier disimpan di sesi (bukan file) — replikasi:
  pandas-free script FIFO pairing + trailing30 bisect; lihat docs
  trading-bot-strategy-audit/references/entry-gate-layers.md utk protokol.
