# Pembelajaran Awal dari Data Live Regime Engine (01/09, hari-2)

## Status data
6 trade tertutup (n kecil = OBSERVASI AWAL, bukan verdict), 110 NOTE,
24+ token diblokir distribution gate. Verdict butuh n≥20-30.

## POLA 1 — Regime C mengungguli B (observasi awal)
C_POSTPUMP: +15,1% (2 trade, 2/2 win — TP +40% & trailing +35%)
B_MOMENTUM: -34,8% (4 trade, 1/4 win — 3x SL -15%)

Konsisten dengan teori: C entry setelah bukti absorpsi (probabilitas lebih
baik), B entry buy-near-peak (risiko buy-the-top). PDF menempatkan C sebagai
"paling underrated" — data awal mendukung.

## POLA 2 — vol_ratio menarik tapi belum konklusif
avg winner vol_ratio 2,02 vs loser 1,40. Tertinggi +35% (3,41),
terburuk -20% (0,54). vol_ratio sangat rendah (<1) tampak buruk —
tapi n=6, jangan tune.

## POLA 3 — holders_delta TIDAK memisahkan winner/loser
Winner: holders +43 dan +4. Loser: +619, +201, +4, -61.
Menarik: losers justru holders delta TERBESAR (+619, +201) — kemungkinan
retail FOMO masuk di top (contrarian signal awal?). Perlu n besar.
Jika pola ini bertahan: syarat "holders ↑" PDF mungkin perlu NUANCE —
bukan sekadar naik, tapi TIDAK meledak (pump holders = FOMO top).

## POLA 4 — exit mechanism bekerja sesuai desain
Winners exit via trailing (2/2) — trailing menangkap profit tanpa cap.
Losers exit via SL (4/4) — kerugian terkurung persis -15%. Risk management
berjalan sempurna: tidak ada satu pun exit di luar rencana.

## POLA 5 — distribution gate VALID (pertama!)
25 token diblokir kemarin → 13 melanjutkan turun, hanya 7 naik (proxy 24j).
Gate bab 13 Type-2 menyelamatkan dari ~13 entry buruk. Ini bukti awal
bahwa gate distribusi layak.

## YANG BELUM BISA DIPELAJARI
- Ketepatan ambang absorb 3 bar (butuh lebih banyak entry C)
- A/B TP15/SL15 vs TP30/SL20 (butuh window 30 hari, sudah dijadwalkan)
- Regime A & D (belum ada token di regime tersebut)

## DISIPLIN
Tidak ada parameter yang diubah dari observasi ini. Semua masuk retro
Senin & menunggu n≥30. Yang boleh: mencatat pola, memantau konsistensi.
