# VONIS — RH lane coverage `liq_mcap_ratio` · 01/01/2027

Menjawab rekomendasi C Phase 3C (CGPT 01/01): *"Perbaikan struktural: pastikan
semua lane menulis liq_mcap_ratio di ctx."* Audit read-only murni.

## Vonis

Seluruh lane RH (**B_MOMENTUM, C_POSTPUMP, D_MIGRATED, DEAD**) konsisten
menulis `liq_mcap_ratio` di `entry_ctx_json` sejak instrumentasi K165
(11/11/2026). Coverage 33 hari terakhir = **100%** (334/334 baris SELL).
**Tidak ada pekerjaan kode yang diperlukan.** → Prasyarat forward RH
TERPENUHI; forward paper validation 2 minggu siap dimulai kapan pun operator
menetapkan tanggal.

## Metode

- Tool: `tools/rh_lane_coverage_audit.py` (read-only, agregasi
  `logs/regime_journal.csv`, baris SELL; hasil tereksekusi 01/01/2027).
- Writer terpusat: `src/regime/engine.py` ~line 4436 —
  `ctx["liq_mcap_ratio"] = round((st.liquidity_usd or 0) / st.mcap_usd * 100, 2)`,
  dijaga kondisi `mcap_usd > 0` (anti div/0, anti None→0).
- Boundary era WIB: K97 = 14/10/2026, K165 = 11/11/2026.

## Rekonsiliasi 891 SELL (3 era, boundary WIB)

| Era | Periode | no_ctx | ctx-tanpa-L/M | L/M known |
|---|---|---|---|---|
| E0 pra-K97 | < 14/10 | 474 | — | — |
| E1 K97→K165 | 14/10–10/11 | 15 | 65 | — |
| E2 pasca-K165 | 11/11–01/01 | 3 | 0 | **334** |
| **Total** | | **492** | **65** | **334** |

Total 891 ✓ — cocok persis dengan rekonsiliasi CGPT (492+65+334).

Per-lane E2 (known/no_lm/no_ctx/broken/invalid):
B_MOMENTUM 250/0/2/0/0 · C_POSTPUMP 45/0/0/0/0 · DEAD 7/0/1/0/0 ·
D_MIGRATED 32/0/0/0/0.

## Koreksi historis (label kedua yang diperbaiki)

Laporan CGPT Phase 3C menyatakan: *"65 ctx-tanpa-lm = lane yang memang tidak
menulis liq (bukan corruption)"* → **salah label**. Ke-65 baris bertanggal
14/10→08/11, SEMUA pra-K165: field `liq_mcap_ratio` baru dimasukkan ke
`_ENTRY_CTX_KEYS` pada K165 (11/11). Sifatnya temporal — instrumen belum
terpasang — identik dengan 492 baris pra-K97 (kolom `entry_ctx_json` baru ada
sejak K97). Sifat missingness "temporal, bukan acuan lane" dari Phase 3C tetap
benar, dan kini terbukti untuk KEDUA gap, bukan hanya yang pertama.

## Validasi kualitas (E2, n=334)

- 334/334 known · 0 ctx_broken · 0 lm_invalid · **0 nilai 0.0 palsu** (None→0).
- Nilai (%): min 3,36 · p25 9,72 · **median 13,99** · p75 27,31 · max 68,31.
- Sebaran: <5% = 12 · 5–30% = 259 · **≥30% = 63 (19%)**.

## Latent bug (non-aktif — 33 hari nol kejadian)

3 baris no_ctx E2 terakhir (28/11 16:31 TRAIL_LIVE, 29/11 04:21 & 08:23
NOMFE_LIVE — exit jalur K85 real-time): posisi lintas-restart kehilangan
atribut `pos.entry_ctx` karena atribut itu in-memory saja; key `"entry_ctx"`
di state JSON posisi dibaca (`_entry_ctx_json_of`) tetapi tidak pernah
ditulis saat serialisasi posisi. Sejak 29/11: 0 kejadian.

## Rekomendasi

1. TIDAK ada perubahan strategi/gate yang diperlukan.
2. Opsional (log-only, kapan saja): serialisasi `entry_ctx` ke file state
   posisi agar exit lintas-restart tidak kehilangan snapshot lagi (n=3
   sepanjang sejarah, terakhir 29/11).
3. RH forward paper validation 2 minggu: SIAP — tinggal tanggal mulai dari
   operator. Baseline pembanding wajib periode sama, mengikuti pola K245.

## Catatan tata kelola

- Audit ini read-only: tidak ada perubahan kode/config/state.
- Vonis ini TIDAK membuktikan threshold L/M ≥30% menguntungkan di RH — itu
  domain eksperimen terpisah (SOL: `preregister_k245_lm30_shadow_0101.md`;
  RH menyusul dengan protokolnya sendiri setelah forward dimulai).
- Dokumen ini menjadi sumber kebenaran terbaru status coverage RH
  (kesepakatan CGPT 01/01), melengkapi arsip keputusan Phase 3C.
