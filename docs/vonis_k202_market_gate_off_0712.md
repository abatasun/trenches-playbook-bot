# EVALUASI K202 — Market-Dump Gate OFF (eksperimen 28/11 → 07/12)

**Dibuat: 07/12/2026 · Status: VONIS — gate OFF dipertahankan (kontra-evaluasi
negatif tipis; tidak ada bukti gate ON menyelamatkan di periode ini)**

## Latar
- K11(ii): BUY di-pause saat global mcap 24h < -3% (`MARKET_DUMP_PCT`).
- K202 (28/11): operator mematikan gate (`market_dump_gate_enabled=False`)
  utk eksperimen 3-7 hari. Hari ke-9 tanpa evaluasi → dokumen ini.
- Shadow `mkt_blocked` (K148) otomatis berhenti menulis saat gate off
  (by-design, lihat cek_shadow_mati_diam_0712.md) → evaluasi pakai
  counterfactual rekonstruksi.

## Metode (jujur + caveat)
- Periode: 28/11 12:00 UTC → 07/12 (126 pasangan BUY→SELL FIFO konsumsi,
  semua regime, jurnal live).
- Proxy kondisi pasar: BTC 24h% rolling per jam (CoinGecko hourly, 241 titik,
  interpolasi linier). **Proxy, bukan global mcap asli.**
- Validasi proxy vs `mcap_24h_pct` real yang terekam di shadow (n=26 overlap):
  bias +0,97pp, stdev 3,63pp, |err| maks 7,96pp → proxy konservatif melaporkan
  dump lebih dalam ~1pp. Sensitivitas ambang -3% dan -5% keduanya dilaporkan.

## Hasil
| Ambang | WOULD-BLOK n | Σ PnL terhindar | LOLOS n | Σ lolos |
|---|---|---|---|---|
| -3% (asli) | 46 | **-$8,32** | 80 | +$187,23 |
| -5% (koreksi bias) | 38 | **-$29,67** | 88 | +$208,58 |

Per-regime (ambang -3%):
- B_MOMENTUM: n=30, Σ -$28,83 (gate ON akan menghindari rugi kecil)
- C_POSTPUMP: n=12, Σ -$30,63 (idem)
- D_MIGRATED: n=4, **Σ +$51,14** (gate ON akan MEMBUANG dua winner +20%:
  0xdafaa1 & 0x6dbe95 saat dump -15%/-17%)

## Interpretasi
1. Arah menukik ke "gate ON untung" hanya -$8 s/d -$30 per 9 hari — **di bawah
   noise** (1 trade SPCX -54,83 = 6x nilai itu; robustness K211: 1 winner bisa
   membalik kesimpulan).
2. Komposisi would-blok didominasi B (30/46) — dan mayoritas B yang diblok
   justru micro-PnL; dua winner D +$51 justru korban terbesar gate ON.
3. Konsisten dgn evaluasi overlay 17/11 (regime_market_overlay_eval_1711.md):
   kondisi pasar TIDAK memprediksi hasil trade di engine ini (PF 0,87-0,94 di
   semua bucket, arah tak konsisten antar half).

## VONIS
**TETAP OFF.** Tidak ada bukti cukup utk menyalakan ulang gate:
- Σ terhindar negatif (gate ON akan rugi) di kedua ambang.
- Sinyal pro-gate terlalu lemah & tidak konsisten antar regime.
- Biaya opsionalitas nyata (2 winner D dibuang saat dump).
Re-evaluasi bila: (a) periode dump ekstrem berulang dgn data mcap global ASLI
(bukan proxy), ATAU (b) n would-blok >= 100. Sampai saat itu, `mkt_blocked`
shadow akan tetap senyap — itu by-design, bukan bug.

## Catatan teknis
- Tool evaluasi: inline (script sesi 07/12); bila re-evaluasi, jalankan ulang
  dgn data mcap global asli dari cache engine bila tersedia.
- Dua kandidat sumber mcap asli utk periode off: (1) log engine `_fetch_market_state`
  cache (tidak dijurnal), (2) shadow bcflip `mcap_24h_pct` (berhenti 04/12).
- File mentah: hasil di teks sesi; patch tooling tidak diperlukan (read-only).
