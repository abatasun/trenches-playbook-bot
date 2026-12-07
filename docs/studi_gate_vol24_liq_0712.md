# STUDI COUNTERFACTUAL — GATE "VOL24 > LIQ" (pertanyaan operator, 07/12)

**Pertanyaan:** kalau semua entry bot regime difilter tambahan "volume 24h harus
LEBIH BESAR dari liquidity", berapa WR/PF-nya?

## Masalah data (jujur, menentukan validitas)

1. **Vol24 & liq point-in-time saat entry TIDAK terekam** di jurnal RH maupun SOL
   (`entry_ctx_json` 0/716 terisi; state hanya menyimpan `liq_history`).
2. Solusi yang dipakai: rasio vol24/liq dari DexScreener **hari ini** per token
   (147/297 token punya data) → **survivorship bias besar**: 306/686 pasangan
   (45%) hilang karena token mati/tak terindeks — dan kelompok hilang itu jauh
   lebih buruk (WR 28%, Σ -$1.878, avg -$6,1/trade) vs yang terukur
   (WR 40%, Σ -$44, avg -$0,1).
3. Arah bias: token yang mati cenderung high-volume-saat-entry lalu dumptree →
   justru kandidat yang paling mungkin WOULD-BLOK. Jadi angka "gate untung"
   di bawah = **batas atas yang menguntungkan hipotesis gate**, bukan estimasi netral.

## Hasil (RH, 380 pasangan terukur; ratio = vol24h/liq dari data sekarang)

| Regime | WOULD-BLOK (vol24>liq) | LOLOS (vol24≤liq) |
|---|---|---|
| B_MOMENTUM | n=38 WR 55% PF 0,89 Σ -$3 | n=74 WR 46% PF 1,19 Σ +$30 |
| C_POSTPUMP | n=12 WR 33% PF 0,37 Σ -$47 | n=146 WR 35% PF 0,94 Σ -$115 |
| D_MIGRATED | n=10 WR 40% PF 0,40 Σ -$24 | n=99 WR 38% PF 1,11 Σ +$76 |
| **Semua** | **n=60 WR 48% PF 0,47 Σ -$74** | **n=320 WR 39% PF 1,01 Σ +$30** |

## Bacaan

- Arah sinyal **konsisten dengan hipotesis**: kelompok yang akan diblok gate ini
  berperforma lebih buruk di semua regime (PF 0,37-0,89 vs 0,94-1,19).
- Tapi magnitude kecil: memblok 60 trade menghemat -$74 dalam periode jurnal penuh
  (~2 bulan) ≈ -$1/day — di bawah noise (1 trade SPCX -$55 = 74% dari total itu).
- **45% data hilang** dgn rata-rata -$6/trade — kalau token-token itu (yang
  probabilistik paling banyak WOULD-BLOK) dimasukkan, penghematan gate bisa
  naik beberapa kali lipat, TAPI tidak bisa diukur dari data yang ada.
- Proxy hari-ini ≠ kondisi saat entry (token bisa berubah regime vol/liq drastis).

## Keputusan (konsisten disiplin repo)

**TIDAK dipasang sebagai gate live.** Bukti saat ini: arah menjanjikan, magnitude
kecil, data cacat survivorship 45%. Sesuai pola K242: pasang SHADOW dulu
(`shadow_volliq.py` — catat vol24 & liq point-in-time tiap BUY semua regime ke
.jsonl), kumpulkan data forward bersih ≥ n=30-50 close, baru counterfactual
sahih & preregister kriteria vonis. Bonus: shadow ini sekalian menambal celah
infrastruktur (entry_ctx kosong) yang sudah lama jadi debt.


## UPDATE 08/12 — variasi operator: gate komposit (vol24>liq AND tx>=300) & sweep tx

Kelompok LOLOS (ratio>1 AND tx>=300): n=57 WR 47% PF 0,41 Σ -$77 — masih kalah
dari SKIP (PF 1,04). Syarat tx tidak menyelamatkan gate vol24>liq.

**Temuan sampingan yang layak diteliti:** jumlah TX 24h SAJA (tanpa syarat ratio)
menunjukkan pola monotonic hingga ambang 1000:
- tx>=300: n=127 WR 52% PF 1,26 Σ +$86
- tx>=500: n=91 WR 51% PF 1,51 Σ +$92
- tx>=1000: n=81 WR 54% PF 2,46 Σ +$159 (TRAIN PF 4,02 / OOS PF 1,79 — dua-duanya positif)
- tx>=2000: n=61 WR 46% PF 0,70 Σ -$27 (inversi di ekor — churn ekstrem justru buruk)

**K caveats (jujur):** (1) survivorship bias sama — 534/686 pasangan tanpa data;
(2) konsentrasi token: n=81 hanya 14 token, Σ didorong 2 token (0x39dbed3a +$112,
0x4f5bd1f3 +$71); (3) tx = data hari ini, bukan saat entry; (4) PF 2,46 dgn n
kecil + konsentrasi = belum cukup untuk gate. Status: KANDIDAT RISET lanjutan
via shadow point-in-time (catat tx24+vol24+liq tiap BUY), bukan keputusan gate.
