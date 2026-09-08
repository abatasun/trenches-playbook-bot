# K52 — Distribution Score: TP Exit Berbasis Perilaku On-Chain

**Status**: DESAIN (belum implement) — dijadwalkan uji pasca evaluasi Senin 09/09
**Penulis**: sesi 09/09 dengan user ("full on-chain yang bisa dihitung matematis",
"diatur dengan analisa penyesuaian", "menurut logika pasar")
**Prasyarat**: K51-tahap1 instrumentasi (commit 9ba7f05) sudah jalan — kolom
`holders_at_exit`, `liq_ratio_exit`, `vol_ratio_exit` terkumpul per SELL.

---

## 1. Logika pasar inti

> Saat saya jual, siapa yang membeli di depan saya — dan apakah dia masih ada?

Piramida pembeli memecoin RH (tebal → tipis):
1. Base demand (holder setia, bot entry, DCA)
2. Momentum trader (breakout, keluar cepat)
3. Smart money / whale akumulasi (menopang dip)
4. FOMO retail (terakhir masuk, pertama panik)

Exit terbaik = keluar **sebelum lapisan teratas habis**. Semua lapisan
terukur on-chain (GMGN top-traders/holders + state history).

## 2. Empat sinyal matematis

### S1 — Pyramid Exhaustion (kecepatan; bobot 30)
Lapisan momentum sudah penuh, tersisa fomo retail.
- `seller_ratio = #wallet netflow<-1000 / N` (token.traders)
- `buyer_ratio = #wallet netflow>+1000 / N`
- Picu: seller_ratio naik 3-cycle beruntun AND buyer_ratio < 0.3

### S2 — Whale Profit-Taking (sebab top struktural; bobot 35)
Whale jual bukan karena panik — karena posisinya sudah cukup.
- `avg_unrl_pnl% = mean((price - avg_cost)/avg_cost)` top-10 holders
- Picu: avg_unrl_pnl% > +200% AND netflow whale < 0

### S3 — Liquidity Dry-Up (urgensi; bobot 20)
Benar harus keluar, tapi keluar saat pintu masih lebar (slippage).
- `liq_ratio = liq_now / liq_peak` (liq_history, 11 titik)
- `vol_ratio = vol 3-bar / vol 6-bar` (sudah ada di ctx)
- Picu: liq_ratio < 0.8 AND vol_ratio < 0.6

### S4 — Cost-Basis Confluence (level; bobot 15)
Mayoritas holder besar profit >2x = harga sekarang "kado" bagi mereka.
- `median(price/avg_cost)` top-10
- Picu: > 2.0

## 3. Skor komposit & aksi

```
DS = 30·S1 + 35·S2 + 20·S3 + 15·S4      (S1..S4 dinormalisasi 0-100)
```

Dipakai **saat MFE ≥ +20%** (di bawah itu K50 cut-loss yang kerja):

| DS | Tafsir | Aksi |
|---|---|---|
| ≥ 65 | distribusi matang | EXIT agresif di harga live |
| 35–65 | distribusi mulai | trailing diperketat (15%→10%) + partial exit |
| ≤ 15 | akumulasi lanjut | runner bebas (trail normal) |
| tengah / data tipis | netral | kebijakan normal (fail-open) |

Fail-open teruji: token tua sepi → traders netflow=0 → skor 0 → netral
(kasus GME 09/09). Jangan pernah exit-krn-skor saat data redup.

## 4. Data source — semua teruji hidup 09/09

| Data | Endpoint | Biaya |
|---|---|---|
| netflow per wallet | gmgn token.traders | 0.6s/call |
| top holders + avg_cost + unrealized | gmgn token.holders | 0.6s/call |
| liq/holders history | state (sudah jalan) | 0 |
| vol ratio | bar window (sudah jalan) | 0 |

Total: 2 call GMGN per posisi per cycle hanya saat MFE≥20% (5 posisi ≈ 6
detik/cycle). portfolio.activity terbukti kosong (tier limit) — JANGAN
dipakai. portfolio.profits batch PnL tersedia utk validasi whale.

## 5. Konteks data yang memotivasi (journal 204 SELL)

- Entry saat holders tumpah (Δ<-100): MFE p50 16%, outcome -14.8%
- Entry saat akumulasi (Δ 0..+100): MFE p50 24%, outcome -0.5%
- 71% MFE tercapai ≤2 bar (peak cepat-tajam)
- Give-back: median simpan 25% dari MFE; 10 trade C MFE≥50% exit MINUS
- Batas jujur: entry-ctx TIDAK memisahkan good/bad exit (hd +62 vs +50)
  → sinyal exit harus dari snapshot SELAMA posisi (S1-S4 dirancang begini)

## 6. Protokol validasi (WAJIB sebelum implement)

1. Kumpulkan data K51 ≥7 hari (mulai 09/09 → evaluasi berikut)
2. Untuk tiap SELL baru: hitung DS historis mundur dari state history
   (approximate) → bandingkan DS-at-exit vs keep-rate
3. Kriteria naik: DS memisahkan good vs bad exit dgn separator KONSISTEN
   pada 2 periode berbeda (standar K37)
4. Kriteria gugur: DS tidak memisahkan ATAU membuang win besar → dibuang
   (preseden: K27/K31 ditolak data walau user sudah bilang "ya")
5. Look-ahead: hitung DS dari state history per-cycle (bukan MFE final)
6. Kalau lulus → implement di engine (2 call GMGN/posisi/cycle saat MFE≥20%)
   + eval terjadwal berikutnya sebagai A/B: exit-by-DS vs exit normal

## 7. Batas yang diakui desain

- Proksi top-N wallet (bukan seluruh suplai)
- avg_cost GMGN = estimasi
- Window traders 48j — token sepi = skor 0 (by design)
- Pump ekstra cepat (peak ≤2 bar, 71% kasus): DS bisa terlambat → TP fixed
  40% + K50 tetap lini pertama; DS = lapisan kedua untuk runner

## 8. Related

- K51-tahap1 instrumentasi: commit 9ba7f05
- K50 cut-loss exit-only: commit 4406ff9
- K45 asal-usul cut dini: commit bb046ec
- Evaluasi baseline: cron Senin 09:00
