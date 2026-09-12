# K67 — EVALUASI PENUH REGIME: kekurangan, data masuk/keluar, kesalahan

**Tanggal**: 12/09/2026 · **Sumber**: 255 SELL journal + 400 baris log
**Temuan terbesar**: MFE terbuang = -**$17.064** (94 posisi pernah +≥10% lalu exit rugi)

---

## 1. KESALAHAN TERBESAR (dari data, bukan opini)

### #1 MFE TERBUANG — kelemahan exit machinery
- **94 posisi** pernah profit ≥+10% tapi exit RUGI → total **-$17.064**
- 57 di antaranya pernah ≥+20% (contoh: fable MFE +37% → exit -35%)
- 64 posisi peak CEPAT (≤2 bar sejak entry) lalu exit rugi -$12.462
- Trailing 15%-dari-peak terlambat menangkap peak cepat — pelajaran: peak 4h-bar datang & pergi dalam 1-2 bar

### #2 Loss besar berasal dari trailing terlambat
- 55 loss ≥-30% = **-$26.455**: 29 trailing terlambat, 11 SL -35%
- SL -35% terlalu dalam untuk token hari-awal

### #3 Profit besar sisi lainnya nyata
- 42 win ≥+30% = +$28.157 → edge ADA, masalahnya di retensi profit

## 2. DATA YANG PERLU DIMASUKKAN (belum ada)

| Data | Tujuan |
|---|---|
| **Price tick intrabar** (bukan close 4h) | MFE sekarang dihitung dari bar 4h — peak intrabar tidak terlihat → trailing ketinggalan |
| **Live px polling lebih sering saat posisi open** | SL live-check pernah "$0.0" (5x SL live-check) = data harga gagal saat paling dibutuhkan |
| **Gas & slippage aktual** per trade | Paper belum memotong biaya nyata (live akan -1-2%) |
| **Drawdown-of-token vs entry** (24h-high) | Validasi sinyal insider "buying the bottom" |
| **Time-of-day / session** | Pola: loss lebih banyak di jam tertentu? (belum diukur) |

## 3. DATA YANG PERLU DIKELUARKAN (bias/berisik)

| Data | Alasan |
|---|---|
| **usd legacy kolom** | sudah di-recompute K54c — pastikan tidak pernah dipakai lagi |
| **Regime label DEAD/ghost di statistik** | token mati mengotori rata-rata — pisahkan |
| **Entry era pra-gate dari evaluasi era-gate** | campuran era menyesatkan; bandingkan era-vs-era |

## 4. DATA ADA TAPI BELUM DIMANFAATKAN

Kolom sudah tercatat tapi tidak dipakai untuk keputusan:
`mfe_pct`, `bars_to_mfe`, `holders_at_exit`, `liq_ratio_exit`, `vol_ratio_exit`
→ **K68 candidate: "MFE-aware trailing"** — trailing agresif kalau peak datang ≤2 bar (proven pattern dari 64 posisi -$12.462)

## 5. KESALAHAN STRUKTUR YANG SUDAH DIPERBAIKI (jangan ulang)

- usd legacy bug (K54c), unit mismatch K29, filter wallet bocor K60h,
  K56 market gate, K50 cut — semua sudah. Jangan tumpuk perubahan
  exit tanpa evaluasi (preseden K27/K31).

## 6. ROADMAP POST-EVAL (urutan berdasarkan dampak)

1. **K68 MFE-aware trailing** — potensi memulihkan sebagian -$17K terbuang
2. **SL -35% → -25% untuk token age<7 hari** (bukti: SL dalam = rugi besar)
3. **Live px polling 5-menit saat posisi open** (kill SL "$0.0" cases)
4. Intrabar MFE (butuh data tick — kalau RPC kuat)
