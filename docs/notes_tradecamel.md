# Catatan: tradecamel.lol — TradeCamel (copy-trader rankings, 04/09/2026)

## Apa ini
"Find the trader worth copying" — leaderboard copy-trader fomo.family
(v2 "the doctrine build"). Fitur: rankings trader, trader detail, clan,
raw trade data, discover (request handle baru). Rebuild board tiap sweep
(~3 menit).

## Status akses
- API endpoints terlihat dari frontend JS:
  /api/rankings, /api/state, /api/events, /api/trader/<handle>,
  /api/raw/<handle>, /api/clan/<name>, /api/discover/<handle>
- SEMUA balik 401 Unauthorized dari Python/curl (dengan/ tanpa referer).
  Frontend browser bisa → auth via cookie/session (login-gated) atau
  Cloudflare challenge. Token di HTML cuma Cloudflare analytics.
- Tidak dipaksakan — respect gate.

## Nilai potensial (kalau akses terbuka)
1. Rankings copy-trader = padanan K40 arketipe tapi lebih dalam
   (mereka sudah hitung "worth copying" score)
2. /api/raw/<handle> = riwayat trade per trader → backtest copy-intent
   (jalur 3 rencana L2) jauh lebih mudah
3. Clan system → grup trader → sinyal agregat

## Kapan berguna
- Kalau mereka buka API publik (pola robinhoodtrenches)
- Atau user login manual → cookie bisa dipakai (butuh persetujuan user)
- Sementara: K38/K40 sudah meng-cover kebutuhan (tape + arketipe) dari
  sumber yang benar-benar terbuka

## Verdict
Tercatat, dipantau. Tidak ada aksi sekarang. Kalau user punya akun/
cookie TradeCamel, bisa lanjut eksplorasi dengan persetujuan.
