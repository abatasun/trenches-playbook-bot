# Catatan: robinhoodtrenches.com — Live FOMO Family Trader Tape

> Dianalisa 04/09/2026. Sumber data PUBLIK & TERBUKA — bisa dipakai bot kita!

## Apa ini

Live tape (firmirin) **setiap buy/sell dari top fomo.family traders** di Robinhood
Chain — dengan P/L, win rate, dan hit rates per trader. Dibuat oleh
degenerate_defi. Data fomo.family (platform copy-trading RH) yang dipoll &
ditampilkan gratis.

## API PUBLIK (terbuka, tanpa key!)

- `GET /api/tape` — 120 trade terakhir: ts, tx, side, usd, amount, price,
  handle, followers, wallet, token, symbol, liquidity, flags
- `GET /api/traders` — 108 wallet top fomo.family: address, handle, followers,
  volume, realized_pnl, closed_trades, wins, win_rate, open_bags, open_value,
  unrealized_pnl, net_pnl

## Snapshot data (04/09)

- 108 trader tracked, 59 punya closed trades
- Agregat winrate: **39%** (149/378) — konsisten dgn winrate kita 36-46%!
- Top realized: rasmr +$59.7K (WR 42%), surveillor +$54.5K (67%), change +$53.5K
- Open value terbesar: change $1.97M di 46 bags, bluntz_capital $1.09M

## Insight penting

1. **Winrate whale juga cuma ~39%** — kita (36-46%) sudah di level pemain besar
2. **Token paling aktif di tape**: 0x07a4be (17x), **MEME (12x!)**,
   PONS (10x) — MEME yang kita pantau sedang diakumulasi whale:
   12 BUY $165K, 0 SELL (traderpow +$43K, stigstigstig ~$70K dalam 6 menit)
3. Whitelist whale ini = sumber KOL/SM yang lebih kuat dari handle acak

## Yang bisa diadaptasi (K38 kandidat)

1. **SMART WHALE SOURCE**: 108 wallet terverifikasi profitable — lebih baik
   dari trending acak. Poll /api/traders → whitelist address →
   K28 SM-discovery bisa cross-check dgn tape ini
2. **Whale-flow gate/alert**: poll /api/tape → net whale flow per token
   → alert Telegram saat whale accumulate (contoh: MEME +$165K net buy)
3. **Copy-farm target**: wallet dgn WR>50% & realized>0 = kandidat target
   utk konsep copy-farming unicrit (K36 COPY_WATCH)
4. **Validasi 0xKevin00 fomo-screen**: tape ini dari fomo.family — data
   fomo-holdings bisa diverifikasi silang

## Implementasi murah yang mungkin (K38)

- Poll /api/tape tiap cycle regime (1 call) → agregasi net-flow per token
- Token dgn whale net-buy >$50K & 0 sells → tambah discovery radar [WHALE]
  (pola K28, source=trenches-tape)
- GRATIS, tanpa key, data real-time

## Status
- Ditemukan & diverifikasi API: 04/09/2026
- Kandidat K38: whale-tape discovery feed
