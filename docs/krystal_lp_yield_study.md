# Krystal Auto-Farm Study — Robinhood Chain (2026-08-30)

Sumber: gegemage (magersih) rekomendasi LP automation; API publik Krystal
api.krystal.app/all/v1/vaults (hanya 2 vault RH, keduanya PRIVATE test
allowDeposit=false, milik owner sendiri untuk Yield League tournament).

## Kondisi vault publik di RH: BELUM ADA
Yield League = kompetisi vault privat (2 vault terdaftar, TVL $1.5K + $157,
APR 12.166%/17.642% dari fee sendiri — bukan angka yang bisa diikuti user publik).
Artinya: tidak bisa "deposit ke vault" hari ini. Alternatif = LP manual/managed
langsung ke pool CLMM RH (Uniswap V4-style), atau tunggu Krystal buka vault publik.

## Estimasi fee yield pool RH (data GeckoTerminal 30/08, fee capture 30%, LP $1.000)
| pool | vol 24h | liq | fee LP/hari | APR est |
|---|---|---|---|---|
| NET/USDG 1.5% | $3.3M | $1.06M | $14.02 | 511% |
| CASHCAT/WETH 0.3% | $18.2M | $2.48M | $6.61 | 241% |
| PONS/USDG 0.3% | $16.1M | $2.67M | $5.44 | 198% |
| STONKBROKER/WETH 1% | $3.7M | $7.45M | $1.49 | 55% |
| AI/NVDA 0.3% | $2.9M | $11.4M | $0.23 | 8% |

## Analisis IL (impermanent loss)
- USDG = stablecoin RH. Pair USDG/x: IL hanya dari sisi aset lain → paling aman
- Pair memecoin/WETH (PONS, CASHCAT): IL tinggi saat pump/dump — fee 241-511% APR
  harus dikompensasi dulu terhadap IL sebelum untung bersih
- AI/NVDA: NVDA = tokenized stock, IL moderat, tapi fee kecil (vol rendah relatif liq)
- PONS vol $16M vs liq $2.7M = fee tinggi TAPI PONS = token proyek, dump risk

## Kesimpulan & Proposal LP Yield Bot (paper)
1. Pool kandidat terbaik (risk-adjusted): NET/USDG 1.5% — fee APR tinggi (511% est)
   + USDG side stabil; downside: token NET = proyek baru (IL risk tetap ada)
2. Implementasi paper: snapshot komposisi posisi tiap 6 jam dari on-chain pool,
   hitung fee accrual + IL mark-to-market, journal terpisah, criteria kill sama
   dgn strategi lain (vs HODL, 30-60 hari)
3. JANGAN LP di memecoin pair baru — itu mode kerugian sama seperti SUI di AR v1
4. Tunggu Krystal buka vault publik RH = alternatif tanpa mengelola range sendiri

## Keputusan (menunggu persetujuan user)
- Proposal bot ke-6 "LP Yield Bot" paper $6.000 (diubah dari $1.000 atas permintaan user 30/08), pool NET/USDG 1.5%
- Estimasi hasil: +$14/hari fee bruto SEBELUM IL — IL adalah variabel yang harus
  diukur dulu (mark-to-market 6 jaman) sebelum klaim profit


## KELAYAKAN LIVE (02/09, review user)
Verdict engineering: production-grade. Test 20 passed (15 + 5 kill-switch).
FIX KRITIS: check_kill() tadinya STUB (didefinisi tapi tak pernah dipanggil).
Sekarang diimplement di run_forever: MDD >20% ATAU (30 hari & PnL bersih <0)
-> journal KILL + TG alert + bot stop. Kill criteria sesuai spesifikasi awal.
Batas: paper-only (by design); live swap butuh wallet integration terpisah.
