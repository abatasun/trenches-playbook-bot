# K56-DESAIN — Market Gate Lokal RH Chain (per-BUY)

**Tanggal**: 09/09/2026 — STATUS: DESAIN, keputusan di evaluasi Senin 14/09
**Pemicu**: bedah K54c — entry era baru PF 0.63 (-$8.912); entry 06/09
(market dump day) = 31 trade lolos tanpa satu pun blok K11, mean -5%.

## Root cause

Gate K11(ii) mengukur **global crypto mcap** (CoinGecko 24h) — bukan pasar
RH-chain sendiri. 06/09: global mungkin hanya -2% (di bawah ambang -3%)
tapi token RH dump lebih dalam → gate buta terhadap dump lokal.

## Opsi

| Opsi | Deskripsi | Pro | Kontra |
|---|---|---|---|
| A | Median priceChange24h top-50 pool DexScreener RH → pause < -5% | akurat utk pasar lokal | data agregat baru |
| B | Turunkan ambang global -3% → -2% | trivial | false-block saat RH sehat |
| **C (rekomendasi)** | **A+B kombinasi: global ATAU RH-local dump → pause** | akurat, fail-open per sumber | implementasi ±1 jam |

## Validasi di Senin (WAJIB sebelum implement)

1. Hitung mundur dari journal: simulasi gate-C pada semua entry era baru —
   berapa loss terhindar, berapa win terbuang
2. Kriteria naik: separator konsisten (seperti standar K37/K52)
3. Fail-open: data RH-local tak tersedia → pakai global saja (jangan matikan)

## Konteks data

- entry 06/09: n=31, mean -5% (C: -4.4%, D: -5.3%, B: -100% x2)
- entry 09/09 (pasar pulih): n=6, mean **+16.7%**, WR 50%
- Korelasi pasar-entry kuat → gate lokal berpeluang besar memperbaiki PF era baru

## Related

- K54c journal usd fix: commit cd1bd43
- K11(ii) market gate asli: engine.py `_apply_market_gate` / `_fetch_market_state`
- K52 design: docs/notes_k52_distribution_score.md
