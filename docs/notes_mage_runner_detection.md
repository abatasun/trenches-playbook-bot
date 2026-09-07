# Catatan: Mage "Runner Detection" (September 2026) — Market Microstructure Note

> Sumber: PDF Google Drive (disimpan drive_file.txt di Temp). Technical writer by Mage,
> x.com/magersih — 8 halaman.

## 12 Konsep inti dokumen

1. **Absorption > Momentum** — demand naik tapi harga tidak turun = seller diserap (LADS:
   Demand+Liquidity+Smart Wallet+Runner History − Price Response)
2. **Failed breakdown reclaim** — break support → absorb → reclaim = reflexive squeeze
3. **Downside efficiency** — price change / net sell volume: -25% dgn $70k sell = fragile;
   -25% dgn $300k = kuat. Market merespons buy lebih efisien = regime change
4. **Ugly reaccumulation** — pump → -30% → sideways → -12% → bounce: vol compression +
   liq stabil + repeated absorption = informatif, bukan "dead token"
5. **Wallet memory** — behavioral history > wallet size (avg entry, hold duration, hit rate)
6. **Wallet rotation > count** — old TP + new quality wallets absorb + price tidak collapse
7. **Liquidity migration** — liq tidak hilang, berpindah pool; trend+concentration+migration
8. **Volume without price = hidden pressure** — konteks menentukan
9. **Post-TP reaccumulation** — TP = state transition, bukan exit; demand masih ada = RUNNER mode
10. **Structural TSL** — stop di bawah higher-low terakhir, bukan % arbitrer
11. **Chain regime multiplier** — RH = high flow sensitivity (vol $1.37-1.61B vs liq cuma
    ~$114-160M!) → prioritas: liquidity migration + route concentration + wallet cohorts
12. **Continuation Score, bukan prediction** — state machine:
    PRE-ENTRY → DISTRIBUTION/ABSORPTION/EXPANSION → EXIT/REACCUM/RUNNER

## Runner Score weights (post-entry): Absorption 30%, Structure 20%, Liq regime 15%,
## Smart wallet persistence 15%, New buyer quality 10%, Volume efficiency 10%

## Caveat backtest (penting!): profit memecoin sangat bergantung sedikit extreme winners;
## hapus 3 best trades = bisa balik negatif. Backtest harus: max DD, profit concentration,
## false-positive rate, precision/recall, walk-forward.

## GAP ANALYSIS vs regime engine kita (K45, 07/09)

| Konsep Mage | Status bot kita | Catatan |
|---|---|---|
| Absorption | ✅ sebagian — absorb 3 bar di entry C (bab 13) | belum diukur kontinu post-entry |
| Failed breakdown reclaim | ❌ belum ada | kandidat K46 |
| Downside efficiency | ❌ belum | butuh net sell volume per bar (GMGN ada) |
| Ugly reaccumulation | ⚠️ implisit di C_POSTPUMP (retrace+absorb) | belum eksplisit |
| Wallet memory | ⚠️ K40 arketipe + K41 TC elite = awal | belum per-wallet behavioral profil |
| Wallet rotation | ❌ belum | holders_delta kasar saja |
| Liquidity migration | ⚠️ K35 scan kompetitor (LP bot) | belum di regime entry |
| Volume-price divergence | ❌ belum | |
| Post-TP reaccumulation | ❌ K30 TP = exit penuh, bukan state transition | kandidat besar |
| Structural TSL | ❌ K42 = % trail (15%) | kandidat K46: stop di bawah HL terakhir |
| Chain regime (RH flow sensitivity) | ⚠️ K7 impact-cap + K33 | belum weighting khusus RH |
| Continuation score / state machine | ❌ kita per-regime statis | konsep arsitektur jangka panjang |
| Caveat backtest | ✅ kita sudah pakai walk-forward & skeptis outlier | sesuai |

## Prioritas adaptasi (murah → mahal)
1. **Structural TSL** (K46): stop di bawah higher-low terakhir — data bar sudah ada, pure logic
2. **Post-TP state transition** (K47): setelah TP, jangan exit penuh — cek demand/holders;
   kalau sehat → sisakan 40-60% posisi sebagai "runner mode" (ini akan menangkap kasus fable
   +586% lebih awal; K30 trailing sudah setengah jalan)
3. **Downside efficiency** (K48): butuh netflow buy/sell per bar dari GMGN — cek ketersediaan
4. **Wallet memory**: K40/K41 sudah punya data; tambahkan profil per wallet (hit rate)
