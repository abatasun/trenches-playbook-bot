# K84a — KAJIAN AKAR RUGI C_POSTPUMP RH (01/12)
# Analisis bukan pre-register gate — ini diagnosis dulu (permintaan user:
# "perdalam dulu kaji kenapa C_POSTPUMP rugi besar, mengaca ke bot/strategi lain")
# Script: _konsol_sol_audit/k84a_anatomi.py, k84a2_banding.py, k84a3_hipotesis.py

## 1. Angka dasar
n=347 exit (34% dari semua exit RH) · net **-$13.122** (70% dari rugi lane)
· WR 32% · avg ret per siklus **-3,9%** · biaya median per siklus 3,2%
(biaya saja sudah lebih besar dari ret rata-rata → matematika kalah sebelum strategi).

## 2. TIGA akar masalah (semua terukur, bukan teori)

### AKAR-1: 60% entry C jatuh di token micro <$200k — kohort matematika mati
| mcap (proxy) | n | net | WR |
|---|---|---|---|
| **<$200k** | **184** | **-$15.544** | 23% |
| $200k-1M | 83 | -$3.222 | ~30% |
| ≥$1M | 80 | **+$5.643** | 53% |

KONSISTEN di kedua paruh waktu (paruh-1: -$11.140 / paruh-2: -$4.404 untuk
<200k) → BUKAN kebetulan periode, INI struktur. Coba dikit: biaya median
3,2%/siklus vs ret rata-rata -3,9% — di token micro, tambalan biaya + slippage
membuat edge harus >6% cuma untuk breakeven.

### AKAR-2: trailing 10% K-p3 terlalu rapat untuk karakter bar C
- Exit mix: **trailing n=235 net -$16.967** (sumber rugi terbesar), TP hanya
  50x (+$19.269), SL 37x (-$9.815).
- Median outcome trailing exit **-11,2%** → trailing dipicu TAPI harga sudah
  turun 11% — artinya peak→trigger gap kegedean menangkap jatuh, bukan
  mengunci untung. Hanya 26% trailing exit keluar masih untung.
- Banding lane SOL (engine SAMA): trailing median exit **-5,4%**, 31%
  masih untung → bedanya volatilitas micro-cap RH yang gap besar antar bar.

### AKAR-3: sekat K37/K44 arahnya TERBALIK dari data jurnal penuh
Gate aktif: blok Δholders >+100 (fomo) & <-100 (tumpah). Fakta jurnal:
- Δ>+100 (diblok gate): n=37 **net +$1.556 WR 46%** — justru yang paling profit
- Δ<-100 (diblok gate): n=33 net -$8.414 WR 15% — blok ini BENAR
- Δ-100..0: n=113 net -$2.935 — dibiarkan masuk padahal rugi
→ sisi fomo gate salah sasaran; sisi dump benar tapi band -100 terlalu longgar.

## 3. Solusi kandidat (urut dampak, semua harus pre-register+OOS dulu)

| Kandidat | Bukti awal | Status |
|---|---|---|
| **S1: Floor mcap C ≥$200k** (H1) | membuang -$15.544; kohort ≥$1M profit; K122 pernah buktikan <200k satu2nya kohort rugi konsisten OOS | kandidat kuat — TAPI floor serupa (K122/K90) pernah dimatikan operator (eksperimen 3-7 hari K202/K110) → butuh keputusan operator |
| **S2: Cutloss dini -12% utk mcap<200k** (H2) | sim: -$13.122 → **+$4.642** (Δ +$17,8k) | sim kasar (clip) — harus replay bar-level; cek dulu kenapa c_cutloss (-12% MFE<10%) yg sudah ada tidak menolong (kemungkinan hanya aktif di subset) |
| **S3: Ubah fomo-band**: blok Δ≤0 (bukan >+100), longgarkan sisi fomo | Δ>+100 WR 46% profit; Δ≤0 rugi $4-5k | LAWAN gate aktif sekarang — replay dulu, baru vonis |
| K83 streak guard | +$2,5k FULL RH | ditahan (sebelumnya) |
| K84 V2 gate C | -$18,7k→-$1,4k | supersedd by S1+S2 kombinasi yang lebih presisi |

## 4. Mengaca ke bot/strategi lain (permintaan user)

1. **Lane SOL regime** (engine sama): C net -$117 (hampir BE) — bedanya bukan
   strategi tapi **karakter token**: MFE median 8,5% (vs 19,6% RH), trailing
   exit median -5,4% (vs -11,2%). Micro-cap RH lebih volatil → trailing 10%
   selalu telat. Pelajaran: parameter exit harus mengikuti volatilitas kohort.
2. **Playbook paper Solana** (TP tiers 40/80/150 + SL -35%, trailing TIDAK ada):
   4/4 siklus profit terakhir; exitnya tidak pernah "kena jatuh" karena
   mengunci untung bertahap. Pola ini cocok dgn S2: kunci dini, jangan
   hope trailing menangkap puncak.
3. **Playbook PDF bab 13** (asal strategi): Type-1 healthy dip = volume TURUN +
   holders BERTAHAN; data menunjukkan jurnal C justru entry dominan di
   Δholders ≤0 (n=146, rugi) → bot melanggar kitab asalnya sendiri di kohort ini.

## 5. Yang TIDAK dilakukan sekarang
- Tidak mengubah gate/parameter tanpa pre-register+OOS (aturan user).
- K84 V2 (stop C penuh) jadi fallback kalau S1-S3 gagal diuji; V1 tetap
  paling bersih secara bias.
