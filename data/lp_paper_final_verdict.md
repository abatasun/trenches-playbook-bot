# LP PAPER PLAYBOOK 4663 — VONIS FINAL (evaluasi DITUTUP)

Tanggal: 2026-11-01 (UTC) · Keputusan operator: tutup evaluasi (opsi a)
State diarsip utuh: `lp_paper_playbook.json` (61 closed, 0 open, modal $6.000 paper tak tersentuh)

## Vonis: TIDAK LAYAK LIVE

Strategi LP meme×USDG TVL-kecil ($2k–50k, free-LP, rotasi 6 jam) gagal uji kertas.
Edge fee yield tidak pernah menutup biaya eksekusi nyata.

## Angka final — n=61 closed (61% dari target 100, ditutup dini)

| Metrik | Nilai |
|---|---|
| Kumulatif PnL net | **-$11.623,98** |
| Winrate | 12/61 = **20%** |
| EV/LP | **-$190,56** |
| Profit factor | **0,10** (GP $1.296 vs GL $12.920) |
| Median PnL | -$136,30 |
| Terbaik | +$249,59 (RAETO, 27/10) |
| Terburuk | -$997,29 (LYNX, out-of-range, 26/10) |
| Exit aging>6h / out-of-range | 59 / 2 |

## Dekomposisi rugi (model K120/K121, tervalidasi aktual/est = 1,06x)

| Komponen | Nilai | Porsi |
|---|---|---|
| Biaya eksekusi (slip + swap fee) | **-$11.538,97** | 99% sumber rugi |
| Fee yield | **+$2.998,98** | satu-satunya hijau (+$49/posisi) |
| IL + pergerakan harga | **-$3.083,99** | praktis netral |

## Efek gate K126 (exec>$50 skip, ON 27/10)

| Kohort | n | Σ PnL | exec | win |
|---|---|---|---|---|
| Pre-gate (< 27/10) | 44 | -$9.021,64 | $8.141 | 8/44 |
| Post-gate (≥ 27/10) | 17 | -$2.602,34 | $3.398 | 4/17 |

Per posisi membaik -205 → -153 USD; IL+harga jadi ~0. Gate kerja, tapi ekor rugi tetap ada —
bahkan dengan exec ~$44/posisi (pool lebih dalam), masih rugi konsisten. Ditutup dini karena
angka konvergen dengan evaluasi K126 n=52 (kesimpulan identik) dan gate memblokir semua
kandidat baru (5/5 skip) sehingga n tidak akan tumbuh lagi.

## Pelajaran (untuk strategi LP berikutnya di chain ini)

1. Fee yield meme×USDG TVL-kecil riil ~+$49/posisi ($1.500 sizing) — bukan 5–6%/hari dari modal parkir.
2. Eksekusi $1.500 di pool TVL $2k–50k = biaya $44–500 → strukturnya sendiri yang bunuh EV.
3. IL+harga netral → tidak ada edge arah; exit aging 6h menanggung sisa dump (59/61 aging).
4. Kalau mau lanjut riset LP: butuh pool TVL ≫ sizing (est slip <$10) ATAU jalur first-LP share 100% —
   keduanya tak tercapai di universe filter v2 ini.

## Status mesin saat ditutup

- Cron playbook `16d2d4448970` (:07) — **pause** (reversible: resume bila mau buka ulang)
- Cron sniper `588a0ee61f27` (:23) — **pause**
- Run terakhir 01/11 02:07 UTC: 5/5 kandidat di-skip gate, 0 open, 0 close.
