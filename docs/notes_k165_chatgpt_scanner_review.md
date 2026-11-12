# K165 (11/11) — Review artikel ChatGPT (scanner memecoin) vs bot regime

Sumber: chatgpt.com/s/t_6af3625487988191919aa163f5dadbd9 (rekomendasi tools +
filter preset scalping memecoin). Disimpan: logs/chatgpt_share_k165.txt.

## Overlap: hampir SEMUA tools artikel sudah dipakai bot

| Tools artikel | Status di bot regime |
|---|---|
| DEX Screener | ADA (metadata fallback + bs_entry K151) |
| GMGN.ai | ADA (kline fallback + K84 security + smart-money K28) |
| GeckoTerminal | ADA (metadata & OHLCV primary) |
| Birdeye | ADA (holders fallback) |
| GoPlus / Honeypot | ADA (K84 security gate, all-regime sejak K109) |
| RugCheck | Setara (GMGN security data) |
| Bubblemaps | TIDAK (konsentrasi wallet-hub) — kandidat data baru |
| Defined.fi | TIDAK — kandidat data baru |

## Filter preset artikel vs bot

| Filter artikel | Bot regime |
|---|---|
| Liquidity ≥ $50k | min_liquidity_usd $5k + K33/K98 impact ≤0,6% (lebih ketat sbg biaya) |
| Mcap $100k–$5M | K104 sizing tier per mcap (bukan hard gate; K108 menolak hard gate mcap — sign-flip) |
| Vol 5m ≥ $10k / 1h ≥ $50k | bs_entry K151 sudah tangkap vol_m5/vol_h1 (n=6, shadow) |
| **Buy/Sell Ratio ≥ 1,3** | **bs_entry K151 = tepat sumber ini** (bs_m5/bs_h1) — artikel memperkuat kandidat K151 |
| Buy txns > sell | bs_entry: buys_h1/sells_h1 ✓ |
| **Unique buyers naik** | BELUM ADA — butuh unique-buyer count (DexScreener txns) = data baru kecil |
| Price 5m positif | classification momentum (bars) ✓ |
| **Liq/Mcap ≥ 5%** | BELUM eksplisit — kandidat shadow baru (murah: dari data yang ada) |
| Slippage 1-2% | K33/K98 price-impact est ✓ (setara) |

## Kesimpulan

1. Artikel TIDAK membuka celah baru di sisi tools — bot sudah pakai stack yang
   sama (Dan lebih dalam: 8+ gate, on-chain verdict, jurnal 37 kolom).
2. Yang berguna: **konfirmasi ekstern** bahwa bs-ratio (K151) & momentum-filter
   adalah arah yang benar → memperkuat prioritas taker-split (K162 #1).
3. 2 metrik baru murah yang layak ditambah sbg shadow: **unique-buyers delta**
   & **liq/mcap ratio** (keduanya dari data yang sudah di-fetch — tanpa API baru).
4. Bubblemaps-style konsentrasi holder = kandidat data baru (mahal, tunda).
5. Disiplin tetap: preset angka artikel = titik awal uji, BUKAN angka terbukti —
   persis protokol kita (shadow → OOS → A/B → gate).

## Actionable (update 02:14)

- [x] `liq_mcap_ratio` TERINSTRUMENTASI: dihitung saat BUY di engine ctx
  (`st.liquidity_usd/st.mcap_usd*100`, round 2), masuk `_ENTRY_CTX_KEYS` →
  otomatis terekam di kolom `entry_ctx_json` baris SELL. Log-only, nol gate.
  Test `tests/test_k165_liq_mcap_ratio.py` (4) ✓. Suite 1177 pass. Engine
  restart 02:14 → aktif. Dataset menumpuk otomatis; uji OOS threshold preset
  5% setelah n>=30.
- [ ] `unique_buyers` TUNDA: DexScreener API hanya kasih agregat buy/sell
  counts, bukan buyer unik. Proxy terdekat = holders_delta (sudah ada di
  entry_ctx). Butuh API baru (GMGN traders) = mahal → tunda.
- [ ] (tunda) Bubblemaps/holder-cluster — hanya kalau insider scan K141 tidak cukup
