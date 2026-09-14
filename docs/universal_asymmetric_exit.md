# Universal Asymmetric Exit — Temuan Cross-Mcap (31/08)

## Konteks
User bertanya apakah ada parameter yang bisa dieksplorasi di kelas MID.
Sweep awal (TP=SL simetris) menunjukkan MID tidak stabil → saya sempat
menyimpulkan "MID belum siap". Sweep ASIMETRIS mengubah kesimpulan.

## Temuan: TP +30% / SL -20% (RR 1.5:1) positif di SEMUA kelas mcap

| Token | Kelas | mcap | Trade | Total |
|---|---|---|---|---|
| NET | MID | $7M | 24 | +56% |
| STONKBROKER | MID | $34M | 14 | +112% |
| PONS | MAJOR | $230M | 18 | +201% |
| CASHCAT | MAJOR | $190M | 16 | +89% |

Entry: pump ≥30% dari baseline 20-bar → retrace ≥15% dari peak → absorb
3 bar no-new-low → entry. Exit: TP +30% / SL -20% / max hold 42 bar 4h.

## Robustness checks (semua lolos)
- Stabil di 5 variasi pump/retrace (pump30-40, ret15)
- Tidak sensitif hold_max (5/7/10 hari — exit selalu TP/SL dulu)
- Tahan fee 1.5%/sisi (2.5× fee real) — semua masih positif
- Out-of-sample: positif juga di MAJOR (data tidak dipakai saat sweep)
  → indikasi kuat BUKAN overfit

## Implikasi arsitektur
1. "Aturan per mcap" dalam TP/SL SIMETRIS terbantahkan — yang membedakan
   kelas adalah TP/SL ASIMETRIS (RR 1.5:1) yang universal.
2. Opsi desain: SATU bot unified (universe = semua mcap >$1M, param tunggal
   TP30/SL20) menggantikan pendekatan "param per kelas".
3. Major Dip bot (TP15/SL15) yang baru jadi: backtest-nya tetap positif
   (+65%/+34%) tapi TP30/SL20 lebih unggul di token yang sama
   (PONS +201% vs +65%) → perlu keputusan: update param Major Dip atau biarkan
   paper 30 hari untuk membandingkan langsung.

## Caveats
- Bar 4h, intrabar unknowable (konservatif mode dipakai)
- Survivorship bias (4 token dipilih karena hidup)
- 1 rezim bull RH, 45-59 hari
- Risk:reward asimetris = win rate lebih rendah tapi expectancy positif —
  psikologi eksekusi berbeda dari TP/SL simetris


## KEPUTUSAN USER (31/08): OPSI A
- Major Dip Reclaim tetap TP15/SL15 (jalankan paper 30 hari sesuai rencana awal)
- TP30/SL20 disimpan sebagai hipotesis kedua — TIDAK di-deploy
- Setelah 30 hari: bandingkan performa live Major Dip (TP15/SL15) vs hasil
  backtest TP30/SL20 pada periode yang sama
- Kalau live TP15/SL15 kalah jelas dari benchmark backtest TP30/SL20,
  evaluasi update parameter (dengan persetujuan user, bukan auto)
