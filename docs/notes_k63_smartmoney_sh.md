# K63 — SmartMoney.sh (Smart Money Shell) — alat pantauan Nansen

**Sumber**: https://smartmoney.sh/ | **Tanggal**: 11/09/2026
**Jenis**: Terminal retro-CRT open-source (satu file HTML) — front-end data Nansen

---

## Apa ini

Front-end untuk **api.nansen.ai** (Nansen API) — menampilkan smart-money
activity dalam terminal CRT interaktif. Butuh **Nansen API key milik
sendiri** (key di RAM, tidak disimpan). Mode demo tersedia tanpa key.

## Fitur (dari source code)

1. **The Tape** — live feed 1.000 fill per chain, refresh per menit
2. **The Pulse** — SM DEX flow 1 jam terakhir, refresh per menit ("TRUE ALPHA")
3. **Netflow Ladder** — birth scan tiap 5 menit; flow ladder harian/mingguan
4. **Screener** — per 5 menit
5. **Consensus Ranking** — rank = distinct-wallet consensus, bukan raw dollars
6. **MC Band filter** — mcap ceiling: off/15M/5M/1M/250K
7. **Chains**: Solana, Base, Ethereum, **Robinhood**, BSC (RH native ✓)
8. Trade receipts, alert chime, budget credits system

## Nilai terbesar untuk fleet

**Konsep consensus ranking**: "One whale aping $2M is a headline; eleven
funds each buying quietly is a signal" — persis solusi untuk masalah
jackpot-dependent di seleksi wallet (K60e). Token yang diakumulasi
8+ wallet SM sekaligus = validasi multi-wallet, prioritas T2 gate.

## Batasan

- Butuh Nansen API key berbayar (credits system — bisa "live feed paused")
- Read-only, tidak ada eksekusi
- Browser terminal, bukan API siap-integrasi

## Status

ALAT EKSTERNAL — bukan bagian fleet. Gunakan manual untuk validasi
token kandidat mirror. Konsep consensus-ranking bisa diimplement
sendiri di K28-ext (hitung distinct-wallet akumulator per token dari
whale_flow data yang sudah kita punya).
