# K188e - Pre-registrasi uji floor K122 di Solana (27/11/2026)

Ditulis SEBELUM verdict 48 jam pertama keluar. Tujuan: mencegah rasionalisasi
setelah melihat hasil (post-hoc fitting).

## Pertanyaan

Apakah floor mcap K122 (USD 500.000) yang di-tune pada pool Robinhood
menghalangi setup yang layak di Solana?

## Fakta awal (27/11, sebelum uji)

- Kandidat Solana yang ditolak floor: mcap USD 40.000 - 70.000, C_POSTPUMP.
- 5 dari 7 baris jurnal Solana hari pertama gugur di gate floor, 2 di gate
  distribusi. Jadi floor adalah pembatas utama, bukan kualitas setup.
- Di RH, data pra-floor (25/10) menunjukkan band mcap < 500k dengan liq >= 50k
  punya PF 1,90 (n=71, +6.489 USD). Setelah floor aktif, band itu kosong -
  sensor datanya dimatikan oleh floor itu sendiri (dokumen K147).

## Bukti yang SUDAH ada dan berlawanan arah (dibaca 27/11, setelah prereg ditulis)

Sumber: komentar K122 di `src/regime/config.py` (jurnal live 25/10, 538 SELL):

- Kohort mcap < 200k: satu-satunya kohort rugi KONSISTEN di kedua sisi
  split-waktu -> TRAIN PF 0,60 (net -11.503, n=124), TEST PF 0,50
  (net -5.869, n=124).
- Biaya di kohort itu 9,16% vs 1,25% di mcap > 3M. Slippage, bukan fee.
- Kohort 200-500k yang ikut terbuang: breakeven stabil (TRAIN 1,06 / TEST 1,06).

Implikasi: kandidat Solana hari ini (mcap 40k-70k) persis kohort yang kalah
konsisten di RH. Prior-nya NEGATIF. Jadi hipotesis kerja bukan "floor terlalu
tinggi", tapi "playbook post-pump butuh mcap >= 500k, dan di Solana populasi
post-pump mayoritas 40k-500k" - masalah universe, bukan gate.

## Instrumen (dipasang hari ini, 27/11 10:51)

1. `src/regime/shadow_floor_alt.py` sekarang per-network.
   - Robinhood: TIDAK BERUBAH (mcap >= 100k, liq >= 50k).
   - Solana: mcap >= 20k, liq >= 10k, floor pembanding tetap 500k.
   Setiap kandidat yang ditolak floor dicatat ke
   `logs/regime_shadow_floor_alt.jsonl` + verdict 48 jam (WIN +50% / DEAD -30%,
   tie-break DEAD).
2. Jurnal engine Solana (`logs/regime_journal.csv`) mencatat SEMUA token yang
   dilihat, termasuk yang ditolak. Ini sampel tanpa survivorship.
3. `tools/_sol_floor_cf.py` - counterfactual dari bar historis. Dipakai untuk
   backfill bar token yang muncul di jurnal (bukan dari daftar top pool, yang
   bias ke big-cap).

## Aturan keputusan (dikunci sekarang)

Evaluasi pada 11/12/2026 (14 hari) atau saat n_verdict >= 20, mana yang dulu.

- LANJUT uji floor alternatif (lane paper terpisah, bukan ubah live) jika:
  n_verdict >= 20 DAN expAvg band 20k-500k >= +10% DAN DEAD% <= 40%.
- TAHAN floor 500k jika: expAvg < 0, ATAU DEAD% > 55%, ATAU n_verdict < 20
  (sampel kurang - bukan bukti, jangan dipaksa).
- Zona abu-abu (0% s/d +10%): perpanjang 14 hari lagi, jangan ubah apa pun.

Catatan: apa pun hasilnya, perubahan hanya lewat lane paper baru. Tidak ada
perubahan langsung ke gate live.

## Hasil arm historis (27/11, data legacy Jul-Agu, 40 pool, 61 setup)

Metrik: proxy WIN +50% / DEAD -30% dalam 48 bar (bukan TP/SL engine).

Bucket mcap: <100k n=5 expAvg +21,1 | 100-250k n=6 +10,0 | 250-500k n=6
+23,3 | 500k-1M n=6 +36,7 | >=1M n=38 +2,2.

Split waktu (cutoff 22/08):
- Floor live (>=500k): TRAIN n=26 expAvg +12,6 / TEST n=18 expAvg -1,3.
- Ditolak floor (100-500k): TRAIN n=7 expAvg -7,1 / TEST n=5 expAvg +50,0.

Kesimpulan arm ini: TIDAK konklusif. n per band 5-7, tanda berbalik antar
split (train negatif, test positif ekstrem). Ini noise, bukan bukti. Sampel
legacy juga didominasi mcap >= 1M (38 dari 61 setup), jadi tidak representatif
untuk band yang dipersoalkan.

## Batas metodologi (jujur, bukan formalitas)

- mcap historis di probe dihitung dari snapshot sekarang x rasio harga bar.
  Valid hanya jika supply token konstan; token dengan burn/vesting bisa bias.
- Sampel legacy (data/pools, Jul-Agu) didominasi mcap >= 1M, jadi TIDAK bisa
  menjawab pertanyaan floor. Angka legacy hanya directional.
- Verdict 48 jam tidak melihat likuiditas eksekusi; slippage Solana di mcap
  40k bisa jauh lebih besar dari RH.
