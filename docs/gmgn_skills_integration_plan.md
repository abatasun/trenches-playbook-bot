# GMGN Skills — Rencana Integrasi Trenches (2026-08-31)

## Terbukti bekerja untuk RH chain (live test 31/08):
- `gmgn-cli token info --chain robinhood --address <tok>` — holder_count, liq, supply, open ts
- `gmgn-cli token pool --chain robinhood` — pool depth, reserves, initial liq (untuk LP_locked)
- `gmgn-cli token holders --chain robinhood --order-by amount_percentage` — top holders + cost basis + % (untuk distribusi)
- `gmgn-cli token info` — dev launch history, CTO flag (untuk dev_bersih)
- `gmgn-cli market kline` — OHLCV fallback (SUDAH diintegrasikan ke collect.py)

## Skill → KARNE mapping (skor potensi 4/12 → ~10/12):
| Karne field | Skill GMGN | Data baru |
|---|---|---|
| LP_locked (n/a) | token pool | pool depth, initial vs current liq |
| distribusi (n/a) | token holders | holder tags (bundle/rat/sniper), funding source |
| dev_bersih (sebagian) | token info | dev launch history, best ATH, CTO |
| mint/freeze_revoked (sudah) | token security | renounced status |
| top10<20% (sudah) | token holders | akurasi lebih tinggi |

## Tier 2 (sinyal baru, observasional dulu):
- Smart Money Exit Signal (track smartmoney --side sell) — early warning SM dump
- KOL Call Signal — evaluasi kualitas caller
- Migrated Token Quality Screener — discovery berkualitas (mcap 50-200K, liq>10K)

## Tier 3 (TIDAK untuk paper): trading execution skills (limit order, TP/SL, trailing)

## Urutan implementasi disarankan:
1. gmgn_kline (SELESAI 31/08)
2. token info/pool/holders → KARNE fields baru (dev_bersih kaya, distribusi, LP_locked)
3. Smart Money Exit Signal → sinyal observasional, journal terpisah
4. Evaluasi 30 hari → baru pertimbangkan menaikkan KARNE weight


## TAHAP 3 — SELESAI (31/08): src/trenches/gmgn_signals.py
- sm_exit_signal(): agregat SM sell >=3 wallet/token = early warning dump → logs/gmgn_signals.jsonl
- kol_call_signal(): KOL call events RH (trigger_mc vs ath vs mc_now) — live test: 1 signal aktif
- Newly Created / Migrated Screener RH: return 0 (feed mengikuti launchpad Solana) — dicek ulang berkala
- Integrasi: cron trenches monitor / LP tick memanggil run_all(chain) — sinyal dicatat jsonl utk evaluasi
