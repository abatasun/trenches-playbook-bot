# Watch-items regime engine — kasus 08/11/2026 (permintaan operator)

Dua watch-item dari investigasi FOBO/DOPE. Vonis masing-masing butuh pola berulang:
**≥3 kejadian dalam 1–2 minggu** → baru bahas sub-gate (standar audit: jangan ubah rule karena n=1).

## 1. NOMFE-miss (kasus DOPE 08/11)

- Trade: B_MOMENTUM BUY 08/11 00:01 @ $0,0074135 ($500, mcap $7,41jt)
- Exit: K134 NOMFE 13:02:22 @ $0,007389 (-0,33%) — bars 2, MFE 0,0% < 10%, 13 jam flat
- Pump: mulai **13:16–13:17** (14 menit SETELAH exit), +77%, vol $482k/hour-candle
- Counterfactual: TP +10% ($0,0081548) disentuh **13:19** → K133 TP-live bakal fill +$50
- Selisih: -$1,65 vs +$50 = **~$52 per kejadian**
- Bukti: `regime_journal.csv` line ~27185-ekuivalen (token 0xf9e990ccb47806),
  `shadow_latency_probe.jsonl` probe 12:49–13:02 mfe=0.0, GT OHLCV minute (gap→pump 13:16)
- Yang dipantau: posisi B lain yang NOMFE-exit lalu pump ≤2 jam setelahnya (lihat OHLCV/rekap bs_entry)

## 2. Entry ke pool mati (kasus DOPE 08/11)

- Saat entry: **swaps_1h = 0, buys_1h = 0** (GMGN cache 11:58), 24h hanya 4 swap / $54 (sell-dominated)
- OHLCV minute: **gap candle 376 menit (07/11 22:14 → 08/11 04:30)** — entry 00:01 di tengah gap
- vol_ratio jurnal 1,43 dihitung dari bar 4h era lama (16/10) — BUKAN aktivitas live; bar lolos gate
  bar-stale K-D3 karena data kline "ada" walau pool sepi mati
- Kandidat sub-gate: **BLOCK entry B bila swaps_1h = 0 ATAU gap candle > 6 jam** (data GMGN/DS/GT
  yang sama sudah diambil K140 sweep — nol call ekstra)
- Catatan implementasi nanti: cek saat PRE-entry (cycle scan), bukan sweep pasca-entry
- Pelajaran terkait: vol_ratio ≠ buy/sell dominance; bs-ratio live = shadow K137/K140 (log-only),
  rekap otomatis `tools/bs_entry_report.py` + cron harian 08:35 (job 86f0657d5693)

## Status tooling terkait (sudah live)

- `tools/bs_entry_report.py`: join shadow bs_entry ↔ outcome jurnal; bucket bs_h1 <1.0 / 1.0-2.0 / ≥2.0;
  OOS split otomatis; vonis pas n≥20 closed. Test: `tests/test_bs_entry_report.py` 3 PASS.
- K140 sweep: flaw "DONE sebelum fetch" sudah diperbaiki K154 (GT fallback bila DS bolong) —
  DOPE kehilangan snapshot karena kejadian SEBELUM fix ini aktif.


## 3. TR8-global (mcap <$10M) — TUNDA (keputusan operator 09/11, Opsi A)

- Bukti TR8 sah (n=65, 53/65, +2,5pp, hemat $1.612, OOS +2,0pp) tapi 102/104 trigger era pre-04/11
- Pasca K131/K133/K134 live: TR8 trigger cuma 2x, keduanya IDENTIK dgn exit live (nol deviasi)
- Kohort terdampak (mcap<10M): paired n=2 → OOS kosong
- Risiko (30 hari): 27 winner lambat (MFE>=15%→trail), 21 exit profit mean +5,78% — trail 8%
  memotong ~2% lebih awal dari peak; EV Opsi B ≈ breakeven
- **KRITERIA PASANG: >=3 trigger TR8 yang LEBIH AWAL dari exit live di kohort mcap<10M**
  → pasang via `mom_trail_pct: 10.0 → 8.0` (1 flag) + restart; rollback = kembalikan 10.0
- Monitoring: bandingkan trigger TR8 shadow (logs/regime_shadow_exit.jsonl, rule=TR8) vs jurnal
  SELL live per token — deviasi >0 dgn mcap<10M dihitung


## 4. Anti-chase entry (kasus FOBO #5, 08/11 21:19 — KOREKSI 09/11)

- Trade: B_MOMENTUM BUY $1.000 @ $0,012866 (mcap $12,9jt, tier terbesar) — MFE +3,93% -> trail 8%
  (K131 tier) exit -4,48% (-$44,79); 2 jam kemudian -12%/jam; sekarang -24,5% dari entry
- KOREKSI sinyal: K96 BUKAN alat ukur chase — itu gate satuan quote (band 0,25-4,0 vs GMGN px_ref,
  fail-open); tag rasio 1,59x cuma jejak audit >1,4x. px_ref GMGN sering DINGIN -> rasio bengkak
  pas pump (bisa bukan chase beneran). Bukti bising: FOBO #3 rasio 1,49x WIN +10%, #5 rasio 1,59x
  loss — selisih 0,1x, hasil beda jauh.
- Sinyal mikro yang TEPAT: **chg_m5 = -4,29% saat BUY** (harga mundur 4% di detik entry) + bar 4h
  19:00 vol $183k = 3x normal (pump baruselesai). Entry momentum pas momentum berbalik.
- **KRITERIA PASANG: >=3 kasus entry B dgn chg_m5<0 saat BUY yang berakhir loss**
- Kandidat sub-gate: chg_m5<0 saat BUY -> downsize lot (tier turun 1 tingkat) ATAU skip cycle.
  Data chg_m5 sudah diambil jalur bs_entry/K140 (nol call ekstra).
- Alternatif desain: downsize-only lebih aman daripada blok (FOBO #3 1,49x WIN +10% membuktikan
  blok mentah post-pump membuang winner).


## BACAAN: B_MOMENTUM vs market dump global (analisis operator 09/11)

Pertanyaan: kenapa B entry terus saat dump, padahal "C hidup saat dump, B saat pump"?
Jawaban dari log: gate dump memblok SEMUA regime (4 B-SKIP di malam 08/11), nilai dicek
per-kandidat saat sinyal muncul (cache CoinGecko 30 menit). Entry FOBO 21:19 lolos karena
mcap sempat > -3% di jendela 20:40-22:48. Lane C diam BUKAN karena dump: 312/439 skip C
7-hari = distribusi lower-highs (bab 13); dump hanya 72x. Konsep "C saat dump" keliru:
C = post-pump-reclaim (beli SETELAH pump + retrace), bukan lane beli-saat-dump.

Data awal (proxy log dump-cache 30m, HANYA kandidat yang kena cek saat mcap<=-3 atau
borderline; entry saat pasar > -3 tidak meninggalkan jejak -> bias sumber):
  * borderline pulih (-3.0..-3.5): n=26 closed, mean +0.42%, win 9/26
  * deep dump (< -3.5): n=6, mean +14.79%, win 3/6 (bias survivorship kecil n)
  * Indikasi awal: entry di jendela "pulih borderline" hasilnya flat; ambang -3%
    dgn cache 30 menit bocor ke pemulihan palsu (kasus FOBO 21:19 -$44,79)
  * Status: BACAAN/observasi saja, BUKAN watch-item (butuh log mcap per-entry
    utk data tanpa bias; opsi: tambah kolom mcap_24h_pct di entry_ctx jurnal)


## 5. USAHAN INSTRUMENTASI (disetujui operator 09/11 — masuk antrian, belum dieksekusi)

- Tambah kolom `mcap_24h_pct` di `entry_ctx` jurnal (nilai cache `_market_state` yang sudah
  di-fetch per cycle — NOL call API ekstra).
- Tujuan: tiap entry B/C/D bawa kondisi pasar presisi -> analisis "B vs dump global" bisa
  diukur tanpa bias (sekarang cuma proxy dari log dump yang hanya tercatat saat mcap<=-3).
- Bisa uji hipotesis "jendela pemulihan palsu" (borderline -3.0..-3.5 hasil flat +0.42%,
  win 9/26 — indikasi awal, bias sumber dilaporkan).
- Implementasi nanti: 1 blok kecil di jalur BUY (ctx.setdefault) + test; rollback = hapus blok.
- Kriteria evaluasi: setelah n>=30 entry dgn kolom terisi, rekap mean/win per bucket mcap
  (-3.0..-3.5 vs >-3.0 vs <-3.5) split-waktu -> vonis sub-gate dump-borderline.


## 6. SHADOW B/C-FLIP terhadap dump global (usulan operator 09/11 — "Oke" = catat ke antrian)

Hipotesis operator: dump global -> buka C & tutup B; pump global -> tutup C & buka B.

- Skema: file shadow baru shadow_bcflip: (a) kandidat B yang SINYAL READY saat dump (blok oleh
  hipotesis, log-only) — K148 sudah nyatet balikannya; (b) kandidat C yang sinyal READY saat
  pasar OK tapi diblok hipotesis-flip; kolom mcap_24h_pct per row (gabung dgn usulan #5).
- Pengukuran: extend shadow_blocked_report.py dgn sumber bcflip (join kline 4h, horizon 24/72j,
  lot hipotetis, split-waktu) -> bandingkan mean outcome would-B-saat-dump vs would-C-saat-pump.
- Data awal dari K148 (MKT n=45): entry-yang-diblok-saat-dump outcome avg -19,5%, turun 36/45 ->
  gate dump saat ini TERBUKTI BENAR utk B & C sekaligus; hipotesis "C cocok saat dump" melawan
  data awal (tapi OOS kosong, n kecil -> belum final).
- Kriteria vonis: n>=20 per sisi + OOS split-waktu tanda konsisten (est. 2-3 minggu).
- Implementasi: gabung dgn usulan #5 (kolom mcap_24h_pct) — satu patch, satu restart, dua data.
- Status: ANTRIAN (belum dieksekusi). Rollback = flag shadow_bcflip_enabled=False + hapus blok.
