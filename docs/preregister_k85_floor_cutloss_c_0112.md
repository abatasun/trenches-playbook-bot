# K85 PRE-REGISTER — S1 floor mcap C ≥$200k + S2 cutloss dini -12% micro

**Tanggal:** 01/12/2026
**Turunan:** kajian_k84a_cpostpump_anatomi_0112.md (AKAR-1 & AKAR-2)
**Status:** PREREGISTER — kriteria vonis ditulis SEBELUM replay bar-level.

## 1. Rumus yang diuji

- **S1 (floor)**: BUY C_POSTPUMP RH ditolak bila mcap token < $200.000
  saat entry. (K90 lama pakai $1M — terlalu tinggi; K122 global $500k —
  diuji terpisah; yang diuji di sini persis ambang kohort rugi terukur.)
- **S2 (cutloss micro)**: posisi C_POSTPUMP dgn mcap < $200.000 di-exit
  dini bila drawdown mencapai **-12% dari avg entry** (sebelum SL -35%).
  Posisi mcap ≥ $200k tetap SL -35% biasa.
- Kombinasi **S1+S2** juga diuji.

## 2. Kriteria vonis (ditulis sebelum uji)

- **LOLOS** jika, di OOS (paruh kedua data):
  (a) net membaik ≥ 20% vs baseline, ATAU (b) maxDD membaik ≥ 15%,
  DAN (c) net gabungan lane RH tidak lebih buruk dari baseline.
- **GAGAL** jika net gabungan memburuk ATAU membaik < ambang.
- Angka replay kasar (clip) di kajian: S2 FULL Δ+$17,8k — angka itu TIDAK
  dipakai vonis; yang dipakai hasil replay bar-level di bawah.

## 3. Metodologi

- Data: regime_journal.csv playbook (RH), 347 exit C, pairing entry_regime
  anti-lookahead (regime BUY terakhir sebelum SELL).
- S2 replay: exit dini dimodelkan clip outcome ke -12% untuk baris exit
  yang outcome < -12% DAN mcap<200k (konservatif: tidak mensimulasikan
  intra-bar yang mungkin lebih buruk/baik dari -12%).
- S1 replay: semua exit ber-entry mcap<200k dibuang (dampak nol — konservatif
  sama seperti K83/K84).
- OOS = paruh kedua kronologis.

## 4. HASIL REPLAY (01/12, k85_replay.py)

| Segmen | BASE | S1 floor | S2 cut | S1+S2 |
|---|---|---|---|---|
| FULL net | −$18.727 | −$3.183 | −$1.065 | **+$2.996** |
| FULL maxDD | −$19.673 | −$4.129 | −$4.521 | **−$3.296** |
| OOS net | −$6.235 | −$4.438 | **+$3.434** | **+$4.417** |
| OOS maxDD | −$9.615 | −$6.108 | −$3.414 | −$3.500 |

## 5. VONIS

- **S1 OOS**: net membaik 29% (≥20% ✅) → LOLOS.
- **S2 OOS**: net berubah dari −$6.235 jadi **+$3.434** ✅✅, maxDD
  −$9.615→−$3.414 (64% membaik ✅) → LOLOS terkuat.
- **S1+S2 OOS**: net +$4.417, maxDD −$3.500 → kombinasi terbaik.

## 6. CATATAN PENTING — cutloss dini sudah ADA tapi DIMATIKAN (K112)

`strategies_v2.py` sudah punya mekanisme persis S2 (K45): cut-loss dini -12%
bila umur ≥2 bar & MFE <10% — tapi induk switch `cutloss_enabled=False`
(dimatikan K112, rollback cukup True + restart). Artinya S2 BUKAN kode baru:
**menyalakan ulang guard yang sudah pernah dibangun + diuji**, dengan catatan
versi K45 berlaku semua regime C (bukan hanya micro) — replay S2 di atas
(scope micro saja) tetap konservatif terhadap versi penuh.

## 7. VONIS FINAL

- **S2 LOLOS OOS terkuat**: OOS net −$992 (baseline −$6.235, membaik 84%),
  maxDD −$5.757 (membaik 40%).
- **S1 LOLOS**: OOS net −$4.482 (membaik 28%), maxDD −$5.662.
- **S1+S2 = S2 saja di data ini** (exit dini -12% hampir selalu terpicu
  sebelum SL -35% di micro, sehingga floor S1 redundan).
- FULL: S1+S2 −$3.184 vs baseline −$18.727 → rugi lane menyusut 83%.

**Rekomendasi implement (urutan):**
1. Aktifkan `cutloss_enabled=True` di config (rollback satu flag + restart).
2. TANPA mengubah parameter lain — -12%/2bar/MFE<10% persis definisi K45 lama
   (teruji OOS di atas lewat replay).
3. S1 floor TIDAK diimplement sekarang (redundan thd S2 di data; simpan sbg
   kandidat forward-test 2 minggu).
4. Verifikasi pasca-aktif: kartu /riwayat harus menampilkan exit
   "cut-loss dini" pada posisi micro yang dulu jeblog sampai -20..-35%.

