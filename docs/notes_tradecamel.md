# Catatan: TradeCamel — AKSES TERBUKA ditemukan (04/09/2026)

## Breakthrough
401 ternyata cuma butuh session cookie. Server SET-COOKIE `tc_s` saat GET /
(anonymous session, tanpa login!). Bawa cookie itu → semua API terbuka:

```
GET https://tradecamel.lol/           → Set-Cookie: tc_s=...
GET /api/rankings (dgn Cookie: tc_s)  → 501KB data lengkap 442 trader
```
TIDAK perlu akun. TIDAK perlu kredensial. Anonymous session saja.

## Data yang tersedia (jauh lebih dalam dari K40)

442 trader (365 rated), fields kunci:
- hitRate (% posisi in-profit), typical (multiplier return rata2)
- pnl24h/pnl7d/pnl30d, equity, realisedPnl, tapeWinRateLo
- closedWon/Lost, openUp/Down, clan, record (badge), styleBadges
- perpPnl, txShare, clean30N/C (clean record 30 hari)

## Baseline menarik
- typical median: 0.961 (trader fomo.family rata2 LOSS 4%!)
- inProfitPct: 42% — konsisten dgn winrate ~39% kita hitung kemarin

## TOP by hitRate (kandidat follow-list K41)
| handle | hitRate | typical | pnl30d | closed |
|---|---|---|---|---|
| game_for_one | 70% | 1.15 | +$83.5K | 520 |
| bluntz_capital | 64% | 1.29 | +$1.88M | 54 |
| onlytrifiz | 64% | 1.43 | +$34K | 18 |
| MrBenson | 63% | 1.25 | +$317K | 9 |
| MEADGod | 57% | 1.38 | +$338K | 137 |
| sadcrissy | 55% | 1.09 | +$684K | 320 |
| igivethesis | 55% | 1.09 | +$291K | 27 |

## Kandidat K41 (implement berikutnya)
1. Fetch TradeCamel rankings → follow-list yang jauh lebih baik dari K40
   (kriteria: hitRate>=55 & closed>=15 & pnl30d>0)
2. Cross-check dgn K40 SNIPER — yang lolos dua-duanya = elite
3. Backtest copy-intent: /api/raw/<handle> riwayat trade per trader

## Etika polling
Session anonymous publik, rebuild 3 menit — poll 4x/jam (1 call/cycle)
sama sopannya dgn robinhoodtrenches.
