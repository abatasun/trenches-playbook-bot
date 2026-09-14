# Major Dip Reclaim — Backtest Hipotesis "Aturan per Mcap" (31/08)

## Hipotesis
Token RH dengan mcap besar (MAJOR: PONS $230M, CASHCAT besar) punya volatilitas
lebih kecil dari trench token (MICRO). Karena itu parameter playbook dalam
PONSEN harus diskalakan: retrace/TP/SL 30-40% (MICRO) → 12-15% (MAJOR).

Bukti volatilitas: avg |chg| PONS 7.5% vs NET 12.3%; max retrace 12-hari
PONS 29.3%, CASHCAT 29.4% (dengan parameter MICRO = 0 setup valid).

## Backtest (4h bars, pump30/retrace15/absorb3/TP15/SL15/max hold 7d, fee 0.3%×2)

| Mode | PONS | CASHCAT |
|---|---|---|
| OPTIMIS (TP dicek dulu) | 17 trade, 16W, avg +10.1%, total +172% | 15 trade, 13W, avg +3.4%, total +51% |
| **KONSERVATIF (SL dicek dulu)** | **20 trade, 13W (65%), avg +3.2%, total +65%** | **19 trade, 11W (58%), avg +1.8%, total +34%** |

## Interpretasi
1. Hipotesis terkonfirmasi: parameter MICRO = 0 setup di MAJOR; parameter
   MAJOR = 19-20 trade. Pola ADA dan FREKUEN di kelas besar.
2. Edge positif bahkan dengan asumsi konservatif — PONS paling kuat.
3. CASHCAT tipis (+1.8% avg): fee round-trip 0.6% memakan margin → cocok
   untuk pool fee besar tapi ragu sebagai target trade.

## CAVEATS (wajib diingat)
- Simulasi bar-4h: urutan intrabar (TP vs SL dulu) tidak diketahui → hasil
  sebenarnya di antara mode optimis & konservatif
- Overtrading: 20 trade/48 hari di 1 token → disiplin & slippage real
- Survivorship bias: PONS/CASHCAT dipilih karena masih hidup & besar
- Hanya 48-59 hari, satu rezim pasar (bull RH) — belum diuji cross-rezim
- Data tidak mencakup biaya spread CLMM

## Keputusan
- BOT-7 "Major Dip Reclaim" = GO untuk dibangun (paper, modal $1.000,
  kill criteria 30 hari vs HODL / MDD 20%) — dengan parameter:
  pump 30%, retrace 15%, absorb 3 bar 4h, TP +15%, SL -15%, max hold 7 hari
- Target pool: MAJOR RH (mcap > $50M, liq > $500K) — PONS, CASHCAT, NET, dst
- TIDAK mengubah parameter trenches MICRO sama sekali (strategi terpisah)
