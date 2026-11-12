# K160 — Audit lanjutan DEAD inventory & NOMFE exit (10/11)

## DEAD inventory (check #4)

- FIFO pairing: **0 BUY menggantung** — tidak ada posisi nyangkut sekarang
  (cross-check 1134 state file: 0 strategy_pos terisi).
- Kelas D→DEAD (semua masa): n=10, −$950, 2W/8L, hold med **0,6 hari**
  (max 13,5d). D→D 60d: n=106, −$1.701, 38W/68L.
- Kesimpulan: DEAD-exit paksa TIDAK dibutuhkan — SL/exit normal sudah menutup
  posisi dalam <1 hari sebelum token benar-benar mati. Kerugian DEAD bukan
  inventory, tapi kualitas entry D mcap-kecil (sudah dibahas K108, ditolak).
- 17 token state regime DEAD saat ini — semua tanpa posisi. Amati saja.

## NOMFE exit dini (check #5) — kandidat gate terkuat sejauh ini

Sumber: `logs/regime_shadow_exit.jsonl` (400 baris, 12/10–08/11, 64 token).
Rule NOMFE (bars≥2 & MFE<10% → trigger exit dini): 164 trigger → 143 episode
(24h dedupe per token).

| Metrik | Nilai |
|---|---|
| Episode matched ke SELL nyata (unique posisi) | **40** |
| would med | −0,7% |
| realisasi med | −5,5% |
| WR would vs real | 52/141 vs 16/141 (agg; see below) |
| Net counterfactual (dedupe 1 episode per posisi) | **≈ +$2.294** |
| Delay trigger→SELL med | 4,3h (p90 85h) |

Sign-stability (net would−real per half): half1 +420pp (65/71 menang),
half2 +193pp (63/70) — stabil, positif di kedua window.

Simultaneity: dari 7 episode berakhir ≤−15%, 4 trigger NOMFE muncul **>4h
sebelum** SELL (leading = menyelamatkan), 3 simultan dgn crash (tidak
menyelamatkan). Mayoritas leading.

Sisi give-up: 159pp total di episode dgn real lebih baik dari would — kecil
vs 772pp saving. Skenario delay>12h pun net +391pp (85/91 menang).

Peringatan metodologi:
1. Angka $ adalah counterfactual harga, bukan realized — entry_usd nyata per
   posisi dipakai, 40 posisi saja (103 episode unmatched tidak dihitung).
2. NOMFE saat ini SHADOW — belum gate. Promosi: uji dgn 2 blok (delay≤12h /
   >12h) di 2 half — sudah lolos; disiplin berikutnya = A/B counterfactual
   penuh + user approval, lalu gate + pytest (pola K45/K112 rollback 1 flag).
3. NOMFE & RSI-B (K159) saling melengkapi: NOMFE = exit utk entry tak-hijau;
   RSI≥70 = cegah entry tak-hijau masuk.

## Trail tier besar (TR6)

TR6 hanya 2 trigger (med −2,3%) — sampel belum cukup utk dinilai. TR8/TR10
per-mata-uang mirip realisasi (med would −5,5/−6,6 vs real −5,7) — trail
standard tidak buruk, tidak perlu tightening.


## KOREKSI (11/11, self-correction eksplisit)

Saat menulis notes ini saya menyimpulkan "NOMFE masih shadow, belum gate" —
**SALAH**. Fakta: `nomfe_live_enabled=True` sejak **K134 (04/11)** — gate
NOMFE sudah dipromosikan dan jalan di engine live (K85 real-time, file
engine.py, blok "K134 04/11 NOMFE live"; bukti shadow saat promosi: +$2.124,
menang 29/36, TRAIN +$868 / OOS +$1.256).

Konsekuensi pembacaan ulang K160:
- 40 posisi matched dgn net cf +$2.294 itu = **data pendukung tambahan** untuk
  keputusan K134 yang sudah diambil (validasi ekstern, bukan usulan baru).
- Live NOMFE_LIVE sejak 05/11: 4 close, net -$1,1 (pasar sepi; 0 trigger log
  "real-time NOMFE" — dievaluasi di jalur K85 monitor saat harga live berubah).
- Yang benar-benar tersisa dari K160: **monitor kinerja NOMFE_LIVE forward**
  (n live masih 4; target evaluasi n≥20-30 khusus live), bukan promosi baru.
- Nomor di tabel di atas tetap valid sbg analisis shadow; kesimpulan
  "kandidat gate" koreksi jadi "sudah jadi gate (K134), pantau hasilnya".
