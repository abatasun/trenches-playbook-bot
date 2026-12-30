# KAJIAN REGIME — BACKLOG & TEMUAN (running log)

> Disiplin: TEMUAN DARI n KECIL HANYA DICATAT, TIDAK LANGSUNG JADI PARAM.
> Config FROZEN. Aksi hanya setelah kajian berbasis data (n>=30 per hipotesis).

## Status kajian aktif

### K1 — Stagnation exit (time-stop) — dari kajian thread @magersih O6 (01/09)
- **Hipotesis**: posisi yang tidak pernah sentuh +1.5R dalam N bar = wave mati,
  exit lebih murah daripada menunggu SL.
- **Data yang dikumpulkan**: kolom `bars_to_mfe` + `mfe_pct` di regime_journal.csv
  (aktif sejak 01/09, kolom baru pasca-migrasi header).
- **Kriteria verdict**: n>=30 posisi closed dgn bars_to_mfe terisi.
  Analisis: (1) distribusi bars_to_mfe utk winner, (2) outcome akhir posisi
  yang MFE-nya stagnan (mis. <2R dalam 6 bar).
- **Status**: MENGUMPULKAN DATA. Jangan tune dari kasus tunggal.

### K2 — Proteksi profit Regime C MICRO (fixed TP tanpa trailing) — kasus HOME 01/09
- **Temuan (01/09, n=1)**: HOME (C_POSTPUMP MICRO, entry $0.000158, TP $0.000221)
  bar 11:00 high $0.000219 = +38.9% — MELESET TP 0.9% saja.
  Tidak ada trailing di C MICRO → profit +38% tak terlindungi; kalau reverse
  tanpa sentuh TP, jadi SL -35%.
- **Hipotesis kandidat** (untuk dibacktest nanti):
  (a) trailing opsional utk C MICRO (mis. 20% dari peak setelah MFE >= +15%),
  (b) partial-exit gaya PDF (jual sebagian di +X%),
  (c) TP berbasis high-bar (exit saat high>=TP, fill di TP price — lebih agresif).
- **Kontra yang harus diukur**: bar 4h kasar — high menyentuh TP belum berarti
  intrabar fill di TP price; opsi (c) berisiko look-ahead bias jika fill diasumsikan
  di TP exact. KONSISTENSI dengan partial-TP logic yang sudah ada harus dicek.
- **Status**: MENGUMPULKAN DATA. Dilarang adopt dari n=1.

### K3 — Cost model (dari thread @magersih O2) — TERIMPLEMENTASI 01/09
- `entry_cost_pct`/`exit_cost_pct` = estimasi (fee 0.3% + impact usd/liquidity),
  bukan fill real (bot PAPER). Kolom + MFE live di journal.
- Review lanjutan: setelah n>=30, bandingkan estimasi vs kelas liquidity pool —
  kalau cost est. >2%/sisi jadi sinyal filter liquidity perlu diperketat.

### K4 — Handover regime: strategy LAMA tetap hidup & entry dgn param regime lama — kasus 0xcde4d3 (01/09)
- **Fakta journal**: 03:46 note D→C; 05:07 BUY "MIGRATED entry (demand bertahan 3 bar)"
  dijurnal sbg C_POSTPUMP; 07:50 SELL SL -20% (SL style D, bukan C MICRO -35%).
- **Root cause (kode)**: engine.py — instance strategy hanya dibuat jika
  `token not in strategies or None`. Saat regime change hanya `on_regime_change()`
  dipanggil → MigratedStrategy tetap hidup, logika+param D jalan di bawah label C.
- **FIX (01/09)**: handover dgn ExitOnlyStrategy — posisi TERBUKA dipindah ke
  ExitOnlyStrategy (kelola dgn param asal frozen: SL/TP/trail/max_bars dari pos),
  TIDAK di-re-interpretasi oleh strategi regime baru, TIDAK entry baru.
  Regime change TANPA pos → `_new_strategy_warmed()` = strategy fresh + warm-up.
  ExitOnly selesai (pos close) → strategies[token]=None → cycle berikutnya fresh.
- **Test**: tests/test_regime_v2_handover.py (8 test). Full suite 134 passed.

### K5 — Restore pos mismatch → TypeError (crash live, 14 error) — kasus 0xd33c8f/0xbf3bb8 (01/09)
- **Fakta log live**: `'>=' not supported between float and NoneType` 14x utk token
  B_MOMENTUM; repro = B trailing pos (tp_px=None) di-restore ke PostPumpStrategy →
  `bar.high >= e.tp_px` crash.
- **Root cause**: restore pos lama ke strategi regime saat ini tanpa cek kompatibilitas
  param (B/D pos = trail tanpa fixed TP; PostPump baca tp_px).
- **FIX (01/09)**: (1) guard `e.tp_px is not None` di PostPump manage; (2) restore pos →
  ExitOnlyStrategy (param asal frozen), bukan strategi regime saat ini.
- **Status**: FIXED, verified 134 test + restart live.

### K7 — Liquidity decay gate (cek berkelanjutan, bukan sekali) — 0xd2638a (01/09)
- **Temuan**: 0xd2638a — C_POSTPUMP (label artefak K4, sebenarnya trade D-MIGRATED),
  liq $4.206 < gate min_liquidity_usd $5.000, mcap $4.4K, holders 151, volume ~0.
  Token masuk tracking saat liq masih di atas gate, lalu mengering — bot terus "memegang"
  token mati. Gate saat ini hanya di-cek saat discovery, bukan berkelanjutan.
  (Catatan audit: config regime DEKLARASI min_liquidity_usd tapi TIDAK PERNAH di-enforce
  di engine — berbeda dgn trenches/major_dip yang punya gate aktif.)
- **Skrining 01/09**: dari 11 posisi terbuka, HANYA 0xd2638a di bawah gate. Sisanya OK
  (termasuk 0xcc31c5 $84K yang kecil tapi masih di atas $5K).
- **LEVEL 1 — GATE ENTRY — IMPLEMENTED 01/09** (mandiri, zero risk):
  `engine._apply_liq_gate(ev, liq, min_liq)`: BUY saat liq < min_liquidity_usd
  → jadi NOTE SKIP (bukan entry) + batalkan pos yg sudah dibuat strategi.
  Dipanggil di engine loop sebelum journal. Test: 2 test K7. Full suite 141 passed.
  Gate berkelanjutan: karena cek setiap cycle (st.liquidity_usd live fetch), token
  yang liq-nya anjlok akan terus di-skip dari entry baru.
- **SISA (LEVEL 2-3, belum diimplement — butuh desain & data)**: exit paksa posisi
  yg sudah terbuka saat liq mengering (liq_floor_pct vs entry liq + decay_bars utk
  anti-flapping). 0xd2638a saat ini tetap dikelola ExitOnly sampai SL/trail natural.
- **Status**: LEVEL 1 FIXED + live. LEVEL 2-3 menunggu keputusan desain & n data.

### K8 — Evaluasi kinerja live per regime: TUNDA sampai n≥30 per regime (01/09)
- **Snapshot kinerja 01/09 (12 closed, 11 open, journal asli)**:
  - Realized: 6W/6L (50%), total +$244.6 per $1.000/posisi, avg +2,0%/trade
  - Per regime: C_POSTPUMP n=3 +55,1% | D_MIGRATED n=5 +4,1% | B_MOMENTUM n=4 **-34,8%**
  - B_MOMENTUM satu-satunya yang sistematis rugi (avg -8,7%/trade) — TAPI n=4
    terlalu kecil untuk di-tune (melanggar aturan n kecil)
  - Floating avg +3,8%; terburuk RAM -17,2% (baru entry, dalam batas SL)
- **Kesimpulan kajian**: asymmetry bekerja (SL dibatasi -15/-20%, trailing menang
  s/d +35%) dgn winrate 50% → positif. Gate selektif terbukti nyata: 207 NOTE skip
  vs 23 BUY; contoh 0xcd5108 di-skip 9× → harga turun -26% sejak skip pertama
  (gate distribusi menyelamatkan entry buruk).
- **YANG BELUM BISA DIKLAIM**: edge statistik (n=12 terlalu kecil, bisa variance);
  B_MOMENTUM bocor belum tentu pola (n=4); engine baru live ±2 hari, belum lihat
  regime bearish/market dump.
- **KEPUTUSAN (user, 01/09)**: jadikan KAJIAN saja — biarkan jalan, JANGAN sentuh
  parameter sampai n≥30 per regime. Bahas lagi bila data mencukupi.
- **Pemicu evaluasi ulang**: n≥30 per regime di journal, atau event khusus:
  (a) B_MOMENTUM masih avg negatif di n≥20 → desain fix dgn bukti,
  (b) market dump pertama (regime bearish belum teruji),
  (c) realized kumulatif berbalik negatif.
- **Yang boleh jalan tanpa sentuh parameter**: K1 time-stop (tunggu data
  bars_to_mfe cukup), K3 cost journal (sudah live), monitoring n-per-regime.
- **Catatan tambahan 01/09 — C_POSTPUMP MAJOR belum pernah dieksekusi**:
  6 token MAJOR (≥$50M) pernah masuk C_POSTPUMP; 4 terblokir gate distribusi
  (CASHCAT, 0x042635, 0x27d571, 0x59f954 — lower-highs 3-7, skip benar),
  2 masuk via jalur lain. 0x23d641 yang tercatat "BUY C_POSTPUMP" sebenarnya
  dieksekusi executor B_MOMENTUM (regime change & BUY di log sama, 13:17,
  entry dekat peak setelah bar +38%) — jadi nol BUY murni dari strategi
  C_POSTPUMP-MAJOR. Bukan bug: setup valid ("MAJOR retrace 15% + absorb 3 bar
  + <2 lower-highs") memang langka dalam 2 hari live; jendela retrace 15%
  sempit + classifier 60m bisa melewatkan pola antar-cycle. RECHECK di K8:
  bila di n≥30 C_POSTPUMP-MAJOR tetap 0 eksekusi padahal setup valid terlihat
  di chart → kaji latensi classifier utk MAJOR (jangan sentuh sebelum itu).
- **Status**: DITUTUP sementara — menunggu data, bukan menunggu ide.
- **ANALISA KOREKSI 19:45-20:19 (01/09 malam) — lost beruntun pasca-batch entry**:
  7 BUY batch 19:30-19:48 (CASHCAT, 0x056b42, 0x508ab5, 0x588b07, 0x714442,
  0xcbdfea, 0xf7579d) → koreksi pasar 19:45-20:19 → 3 exit minus beruntun:
  0x714442 -38,7% (stale bars!), 0xf7579d -25,1%, 0xcbdfea -11,6%.
  Realized turun +$921 (20:05) → +$74 (20:19). Semua kriteria FORMAL terpenuhi
  (D: 3 bar ≥95% migrasi + anti-crash bar; B: close ≥90% peak) — BUKAN pelanggaran
  kriteria. Pemisah profit/loss dalam batch yang sama: chart stabil (CASHCAT
  range 10-17% selamat -2%) vs volatility ekstrem (0xf7579d range 25-95%).
  TEMUAN:
  (1) **BUG STALE-BARS — kandidat fix prioritas (level safety K7, bukan tuning)**:
      0x714442 dieksekusi entry padahal bars_4h state stale 104,6 jam
      (bar terakhir 08-28 11:00, kline fetch bermasalah berkali-kali).
      Entry decision pakai fetch live tanpa konteks bar sehat → "dekat peak"
      ternyata peak basi. Proposal: blok entry baru bila bar 4h state >6 jam.
  (2) Celah kriteria D: tidak cek arah holders — 0xf7579d holders turun konsisten
      3.293→3.166 tapi tetap masuk. Kandidat D-v2: holders wajib tidak turun
      3 fetch beruntun.
  (3) Celah kriteria D: anti-crash gate cuma >70%; bar range 25-95% lolos.
      Kandidat: skip bar range >40-50% utk anchor/entry.
  (4) Risiko anti-batch: 7 entry baru dalam 18 menit = kena koreksi serentak.
      Kandidat: max N entry baru per cycle.
  Semua kandidat di atas CATATAN K8 — TIDAK diimplement sampai K8 dibuka,
  KECUALI (1) yang bisa diangkat jadi safety-fix terpisah bila user setuju
  (bug data-integrity, bukan parameter strategi).
- **UPDATE K8 (01/09 22:40) — data koreksi malam lengkap + tabel MFE→exit**:
  Snapshot watchdog (21:10, 22:11): avg floating +0.0% → -3.6% → -2.9%.
  Realized akhir hari: 24 closed 12W/12L ≈ +$377/1k (puncak +$921 @20:05).
  Per regime: C_POSTPUMP n=7 avg +20,3% (RAM +40%, Rabbit +40% — TP 2/2 kena!)
  | D_MIGRATED n=12 avg -2,6% | B_MOMENTUM n=5 avg -14,7% (masih terburuk).
  TABEL MFE→OUTCOME (16 exit): trailing rata2 memberikan balik ~20-24% dari
  MFE; TP fixed cuma memberikan 9,4-9,7% (RAM, Rabbit, HOME). Pola konsisten:
  TP fixed > trailing utk token micro C_POSTPUMP; trailing ketat di volatilitas
  micro = memberikan balik besar. n=16 masih kecil utk tuning — TAPI ini
  kandidat #1 kajian ketika K8 dibuka (kemungkinan: trailing lebih lebar utk
  micro, atau TP-kecil-lebih-dulu utk C_POSTPUMP MICRO).
  K9 gate aktif: belum terpicu di log (belum ada entry token stale) — normal,
  karena entry hanya terjadi saat pola valid + data sehat.
  Kandidat kajian saat K8 dibuka (urutan bukti): (1) MFE→exit / trailing per
  kelas, (2) D-v2 holders-tidak-turun + range-gate, (3) anti-batch.
- **KAJIAN K10 — kualitas jalur discovery vs universe statis (01/09 23:00)**:
  Universe engine 47 token = ±44 watchlist statis (impor awal deploy) + 3
  hasil discovery runtime (kanal trending pools <72j): RAM, HOME, Rabbit.
  HASIL 3/3 discovery: semua dieksekusi BUY dan semua TP +40% (RAM 2x termasuk
  re-entry, HOME, Rabbit) — track record sempurna (n=3, terlalu kecil utk
  klaim tapi arah menarik). Breakdown state 47: C_POSTPUMP 14, D_MIGRATED 6,
  B_MOMENTUM 5, DEAD 1, unclassified 21 (fase awal).
  Pertanyaan kajian saat data cukup (discovery n≥10):
  (a) apakah token dari kanal trending pools punya win-rate/avg-PnL lebih baik
      daripada watchlist statis? (hipotesis awal: ya — trending = momentum
      pasar riil hari itu, watchlist statis = bias daftar lama)
  (b) alokasi discovery: naikkan max_new/cycle kalau (a) terbukti?
  (c) kualitas filter umur (<72j) — berapa banyak discovery yang langsung
      DEAD vs hidup?
  Monitoring: tanda discovery-runtime per token di journal/log sudah ada
  (DISCOVERY log line). Tidak ada aksi kode sekarang — data saja.
- **K9b — live-vs-bar deviation gate — FIXED & LIVE (02/09 00:00)**:
  Bug: 0x714442 BUY @23:42 lolos K9 (bar fresh <1j) tapi harga live $0.0311
  vs close bar $0.0191 = deviasi +63% — kline tidak sinkron dgn live; peak
  "48h" self-referencing dari harga live → entry "dekat peak" palsu →
  SL -38,66% (rugii kedua, identik dgn -38,71% kemarin).
  FIX: `_apply_live_dev_gate` — BUY diblok bila |harga live / close bar 4h|
  deviasi >15% → NOTE SKIP. SELL/NOTE lolos selalu. +4 test.
  Full suite 157 passed. Restart live PID 20524, 0 error.
- **⚡ K8 DIBUKA (02/09 ~10:30) — pemicu (b) market dump + (c) realized negatif TERPICU**:
  Dump nyata: global mcap -3,9% 24h, BTC -1,5% ($77.1K), ETH -2,3% ($2.404).
  Realized total: 43 closed 14W/29L = **-$250/1k** (dari +$921 puncak 01/09 20:05).
  HARI 1 (01/09, market netral): 25 closed -1,0% — breakeven.
  HARI 2 (02/09, dump): 18 closed **-249%** — 15 loss beruntun.
  TEMUAN EVALUASI (bukti journal):
  1. **D_MIGRATED = sumber loss terbesar**: n=21 sum -181,4% (avg -8,6%).
     Khusus RE-ENTRY D (round≥2): **0W/6L, avg -17,7%** — semua gagal di dump.
     Re-entry massal 04:11-08:40 (12 token) tepat sebelum/di-tengah dump.
  2. **B_MOMENTUM terkonfirmasi sistematis rugi**: n=6 W1/L5 avg -18,7% —
     pola konsisten dgn dugaan awal (kemarin n=4 -34,8%).
  3. **C_POSTPUMP tetap satu2nya positif**: n=16 sum +43,6% — TP fixed 5/5
     kena +40% (RAM, Rabbit, PICKLES, HOME, +1), SL 5 sum -160%, trailing
     netral. Asymmetry micro bekerja bahkan di dump.
  4. Exit reason: SL hard n=14 avg -23,2% (dump menembus SL dgn slippage);
     TP fixed n=5 selalu +40%; trailing n=24 avg -5,2%.
  5. MFE→exit tetap: trailing memberi balik ~20-24% MFE (data kemarin).
  KANDIDAT FIX (urutan dampak, butuh keputusan user):
  (i)  PAUSE/COOLDOWN re-entry D_MIGRATED: token yang baru exit (SL/trailing
       minus) di-cooldown ≥6-12j ATAU max 1 round per token per 24j.
       Bukti: re-entry D 0W/6L.
  (ii) MARKET-REGIME FILTER: pause entry BARU semua regime saat global mcap
       -24h < -3% (dump). Bukti: 15 loss dump hari-2 vs breakeven hari-1.
  (iii) B_MOMENTUM DISABLE sementara: n=6 W1/L5 avg -18,7% — di n≥20 kalau
       tetap negatif, tambal/desain ulang (kini n kecil tapi konsisten 2 hari).
  Semua kandidat = PERUBAHAN STRATEGI → menunggu keputusan user (bukan
  safety-fix mandiri seperti K9/K9b).
- **✅ K11 (i)+(ii) IMPLEMENTED & LIVE (02/09 ~10:05, keputusan user "ikuti rekomendasi")**:
  (i) `_apply_cooldown_d_gate` — re-entry D_MIGRATED diblok 12j pasca exit
      minus (`_record_exit_for_cooldown` dipanggil saat SELL dijurnal; exit
      profit TETAP boleh re-entry — bukti PONS r2 +9,2%; C_POSTPUMP tidak
      terdampak — bukti RAM 2x TP).
  (ii) `_apply_market_gate` — BUY semua regime di-pause saat global mcap 24h
      < -3% (fail-open: API gagal → lolos, cache 30 menit). Live check 10:05:
      mcap -3,87% → direct call terbukti menghasilkan "SKIP entry: market dump".
  (iii) B_MOMENTUM TIDAK di-disable (menunggu n≥20 sesuai rekomendasi).
  Verifikasi: 10 test baru (test_regime_v2_k11_gates.py) — cooldown blok/expire/
  profit-lolos/C_POSTPUMP-lolos/tanpa-histori; market blok/lolos/boundary/
  fail-open/SELL-passthrough. Full suite **167 passed**. Restart live PID 8068,
  posisi ter-restore, 0 error. Cycle pertama pasca-restart belum menghasilkan
  BUY attempt (semua token exit kemarin + NOTE distribusi) → gate live-path
  akan terlihat efeknya di cycle berikutnya; direct-call & unit test sudah
  membuktikan perilaku blok.
- **K12 — kandidat kajian exit-awal utk C_POSTPUMP MICRO (02/09, usulan user
  "close saat unrealized hijau tebal")**:
  KONTEKS: user bertanya apakah posisi floating hijau tebal sebaiknya di-close
  manual. Verdict sementara: TIDAK sebagai aksi ad-hoc — bukti jurnal:
  (a) TP fixed selalu +40% (5/5), trailing rata2 -5,2% netral, SL -23% adalah
      masuk yang salah bukan exit lambat;
  (b) profit floating hari ini (+268% / 24 posisi) justru hasil MEMBIARKAN
      posisi jalan melewati fase merah;
  (c) MFE menguap (trailing memberi balik 20-24% MFE) adalah pengorbanan
      nyata TAPI netral-positif — bukan sumber loss utama.
  KANDIDAT YANG AKAN DIUJI (saat K8 produksi cukup data): TP-kecil-lebih-dulu
  utk C_POSTPUMP MICRO — mis. TP +25% daripada trailing 20% — diuji
  apples-to-apples vs trailing current via jurnal (regime C micro saja,
  n terpisah, tidak campur keputusan manual).
  ATURAN DISIPLIN (user, disepakati): TIDAK ada close manual ad-hoc; perubahan
  exit hanya via kajian berbasis data. PSikologi "amankan dulu" = bias jual-
  cepat yang sistematis merugikan E[strategi].
- **🔍 K10 DIBUKA (02/09 ~14:30) — pemicu discovery n≥10 TERPENUHI (13 token)**:
  Discovery 13 token: 8 masuk trade (62% fill), 5 belum (CACHE, NUDES, PAIR,
  QUANT, RADIO — sebagian masih menunggu setup A_EARLY lengkap).
  HASIL CLOSED discovery: 6W/4L, sum +100% → avg +12,5%/token.
  Watchlist statis (22 token): sum -311,9% → avg -14,2%/token.
  **DELTA: discovery +26,7%/token lebih baik dari statis.**
  Per regime (discovery): C_POSTPUMP 10 exits sum +100% | D & B: nol entry
  (discovery token muda <72j memang belum migrasi/berumur).
  POLA UMUR (kunci!): semua WIN discovery umur 16-20j saat ditemukan
  (avg 17,7j). LOSER: fable 9,7j (terlalu muda — belum stabil), VLR 57,2j
  (terlalu tua — momentum habis), ROBINCAT 20j. PICKLES 18j mixed (r1 +40%,
  r2 -35% re-entry pasca-dump).
  HIPOTESIS UMUR OPTIMAL: sweet spot discovery 15-22 jam (pump sudah jalan,
  belum over-extended). <12j terlalu muda (fable), >25j mulai basi (VLR).
  n=10 exit — cukup untuk arah, belum untuk hard threshold.
  REKOMENDASI (menunggu verifikasi n≥15-20):
  (1) Prioritaskan entry discovery: token trending baru diberi prioritas
      cycle (dicek lebih awal) — konfigurasi, bukan parameter strategi.
  (2) Filter umur discovery 15-25j sebagai preferensi (bukan hard gate) —
      catat performa token di luar rentang untuk verifikasi.
  (3) max_new 8 TETAP (kualitas > kuantitas; K10 tahap-2 dibahas setelah n≥20).
  Monitoring otomatis: DISCOVERY log line + journal executor tercatat per token.
- **✅ K13 + K13b + K14 — FIXED & LIVE (02/09 16:00, keputusan user)**:
  K13 live-SL monitor: posisi terbuka + live px <= SL → exit SEKARANG di
  harga live (tidak menunggu bar 4h close). Bukti gap: 0x714442 -38,7% vs
  SL -15%; VLR live di bawah SL 2+ jam pending.
  K13b jurnal jujur: SELL bar-based (ExitOnly dsb) mencatat harga SL palsu —
  sekarang harga jurnal = harga LIVE saat cycle, outcome dihitung ulang vs
  entry asli. (Bukti: VLR SL tercatat 0.00004944 padahal live 0.0000453.)
  **K14 BUG KRITIS ditemukan & fixed**: discovery tokens TIDAK persisten
  antar-restart — 13 token (RAM, Rabbit, VLR+posisi terbuka!) hilang dari
  universe saat engine restart → SL/exit tidak pernah diproses (VLR pending
  SL hampir 3 jam karena ini). FIX: regime_discovery.json (persist + muat
  saat startup, seeded 57 token).
  Verifikasi: 174 passed (167+7 K13). Restart live PID 19832, discovery
  dimuat 57 token, 0 error. VLR exit -35% tercatat (via ExitOnly bar-based
  sebelum K13 sempat picu — cycle timing; K13 akan menangkap kasus serupa
  di masa depan tanpa jeda).
- **🔍 K15 — DIBUKA (02/09 ~17:00): Smart Money feed sebagai sumber discovery PRE-TRENDING**:
  Scan awal (feed 200 SM trades, robinhood): 3 token akumulasi multi-wallet
  — SPX6900 (+366, 6 wallet), SPCE (+1.126, 5 wallet), N (+1.137, 4 wallet),
  semua LP pons_v2/longxyz, security bersih (honeypot no, tax 0, renounced).
  TIDAK SATU pun di universe bot — SM masuk SEBELUM token naik trending.
  HIPOTESIS: smart wallet akumulasi → token naik → masuk trending → baru
  ketangkap discovery kita (K10). Artinya ada jendela lead-time antara
  akumulasi SM dan trending — kalau entry di jendela itu, hasil lebih baik.
  RENCANA UJI:
  (1) Watchdog smartmoney_watch.py (sudah live, 6 jam) diperluas: catat
      token akumulasi SM (net buy >$300, >=3 wallet) ke log terpisah.
  (2) Setelah 1-2 minggu: bandingkan hasil trade token yang PERTAMA
      terdeteksi via SM feed vs via trending discovery (K10 cohort).
  (3) Kalau SM cohort lebih baik → tambah jalur discovery kedua dari SM feed
      (sumber pre-trending), konfigurasi baru — bukan mengubah strategi.
  CROSS-CHECK awal: tidak ada overlap SM feed vs posisi bot (SM main di
  token pre-trending). Data baseline disimpan: hermes cache sm_scan.json.
  K10 TAHAP-2 LIVE (02/09 22:20, pemicu tercapai: n=16>=15): max_new
  8 → 16. 174 test passed, restart PID baru. Bonus fix K13c: bug outcome
  SELL exit-only (0x2c2a75 keluar +69,8% tapi jurnal 0,00% — entry asli
  diambil dari journal BUY terakhir, bukan ev.price). USD 698,34 tercatat
  benar; % kini juga benar utk exit-only.
  K17-WHALE-HUNTER (02/09 17:30, script k17_whale_hunter.py): scan top-30
  holders dari 15/26 token likuid (11 rate-limited, di-scan ulang nanti) →
  56 whale RH terkumpul (filter: usd>=$50K, bukan LP, profit>=0, not suspicious).
  WHALE INTI (di >=2 token): unipcs (dari StarPlatinum list! PAIR/PONS/RAM
  $4,5jt), W3-superwhale ($6,9jt CASHCAT/PONS), W1-whale ($6,9jt),
  0x88d25c (baru, $5,3jt CASHCAT/PONS).
  SUPER WHALE single: 0x841ed6 $22,9jt CASHCAT (+9,3jt profit!), 4 PONS whales
  $3-4jt masing2.
  INSIGHT: PONS & CASHCAT = token paling dipegang whale besar RH. W2 yang
  kita pantau (0x7e3ba6) terkonfirmasi jadi salah satu PONS whale.
  Data: logs/k17_whale_rh.jsonl + k17_whale_rh_core.json.
  FOLLOW-LIST BARU (02/09, dari tweet @starplatinum_): 14 top trader
  multichain (PNL $1-3,8jt) — disimpan logs/k15_follow_wallets.json.
  VERIFIKASI robinhood chain (3 teratas dicek): realized di chain ini kecil
  (DumbCrayonEater +28K dgn 480 token transfer-in, unipcs -17K, change
  +159K burn-heavy) — PNL besar mereka dari SOLANA. Dua wallet dengan
  aktivitas robinhood nyata: DumbCrayonEater (aktif 18:27 hari ini),
  change (burn-heavy HOODL). Watchdog smartmoney akan otomatis menangkap
  transaksi mereka kalau mulai aktif di chain ini.
- **Status**: DITUTUP sementara — menunggu data, bukan menunggu ide.
- **🔍 K16 — DIBUKA (02/09 ~17:30): SL recovery-rate study**:
  PERTANYAAN USER: token yang di-SL, pulih atau tenggelam? (dipicu temuan
  9 token SL kemarin sekarang +19% s/d +205% di atas level SL).
  DATA BASELINE (02/09, 14 SL hari 1-2): pulih >10% di atas SL = 9 token
  (0xcde4d3 +205%, fable +80%, 0x588b07 +74%, 0xee0d95 +44%, 0xd42a49 +44%,
  0xa70fc6 +42%, ROBINCAT +36%, 0xd1c2f6 +29%, 0x508ab5 +22%) | tenggelam
  lebih dalam = 5 (0x714442 -48%, HOME -73%, VLR -36%, 0xf7579d -33%,
  0xcc31c5 -15%). RASIO 9:5 (64% pulih) — SATU HARI, belum sah.
  KONTROVERSI YANG DIUJI: SL -20% di D_MIGRATED mungkin terlalu ketat utk
  dump market (K11 data: 14 SL dgn avg -23,2% = slippage bar-based).
  KONTRA yang jujur: survivor bias — yang pulih terlihat, 0x714442/VLR/HOME
  tenggelam lebih dalam tanpa SL akan lebih parah. SL menyelamatkan juga.
  RENCANA UJI:
  (1) Watchdog k16_sl_recovery.py (baru): tiap SELL dgn outcome minus →
      catat entry/SL/ts; pantau harga live vs SL di snapshot berikutnya
      (1-3 hari): PULIH (>SL) vs TENGGELAM (<SL×0.8).
  (2) Korelasikan dgn: regime, mcap, umur, kondisi market saat SL (mcap24h
      sudah terekam di k8_snapshot).
  (3) Setelah n≥20 pasca-SL: kalau pulih-rate >60% & market-dump korelasi
      kuat → kandidat "dump-soften SL": SL di-soften -20%→-30% HANYA saat
      market gate aktif (mcap<-3%), normal -20% saat pasar sehat.
      PERUBAHAN STRATEGI → menunggu keputusan user dgn data lengkap.
  Catatan: jangan sampai jadi alasan "jangan SL" — 0x714442 tanpa SL akan
  HASIL BASELINE PERTAMA (watchdog live 02/09 17:45, 32 SL events):
  PULIH 21 | TENGGELAM 7 | NETRAL 4 → **75% SL pulih di atas level exit!**
  Top pulih: 0xcde4d3 +205%, ROBINCAT +111%, PICKLES +85%, 0x588b07 +74%,
  fable +54%, 0xcbdfea +52% (semua vs harga exit SL masing2).
  Catatan: usia SL kebanyakan <1 hari — recovery cepat ini khas dump-pulih,
  perlu deret waktu utk tahu apakah PULIH bertahan atau hanya dead-cat.
  -48% dan terus; SL tetap pelindung utama. Kajian ini soal TIMING SL vs
  kondisi market, bukan menghapus SL.
- **🔍 K18 — DIBUKA (02/09 ~19:30): Whale-Accumulation Watchlist (mcap kecil + kompak)**:
  Scan 63 wallet terverifikasi → holdings never-sold (>=70%, >=$150) →
  token dgn >=2 whale besar menahan bersamaan + mcap < $11jt.
  6 KANDIDAT (data 02/09):
    wire      mcap $1,52jt | 3 whale | liq $171K | umur 47 hari (1121j)
    LUCIA     mcap $1,12jt | 2 whale | liq $308K | vol24 $7,3jt (turnover 6,5x!)
    SLUICE    mcap $179K   | 2 whale | liq $38K  | paling kecil/berisiko
    DTF       mcap $7,83jt | 3 whale | liq $285K | vol24 $2,3jt
    MANCER    mcap $4,94jt | 2 whale | liq $632K | likuiditas terbaik
    HOOKR     mcap $10,8jt | 2 whale | liq $689K | W1-whale pegang $104K
  (semua belum di universe bot — jendela pre-trending, seperti K15)
  UJI KAJIAN: pantau 6 token ini — berapa yang masuk trending/discovery
  bot dalam 1-2 minggu? Kalau masuk dan K10 sinyal menangkapnya, sinyal
  whale-accumulation = validasi awal entry. Kalau tidak masuk trending
  tapi naik sendiri → sinyal whale berdiri sendiri (lebih kuat!).
  rekap disimpan: hermes cache + data di bawah.
  ADDRESS (full):
    wire   0x8ecea3d0e648db646d824aa51eedeb16ac3d6878
    LUCIA  0xae12303bd73442d3c8dba9a58b164070d78a1e18
    SLUICE 0xb48d34dd8b53324cb8525461c8e548522db885ec
    DTF    0xee5576fa1bcaa380e591d01245f406f3f384eb01
    MANCER 0xc72f232a6869e6cf34dc06129affd07f8a2a246a
    HOOKR  0x18e674231a58c239dc7daedcffe15ec3a24cff5c
  Monitoring: cek manual / tambah ke smartmoney_watch scope nanti.
  TAMBAHAN K18 (03/09 dini hari): QUOTRON 0x5a86828efd322bfb16d93cfe
  d16ee9bc14940d7f — mcap $10,4jt (<$11jt pass), umur 20 hari, liq $420K,
  vol $1,05jt, 24h +0,7% stabil. AKUMULASI KUAT: 5/15 top holders netflow
  positif (TOP1 +$38K memegang $1,47jt/14,2%, TOP11 +$127K, TOP6 +$19K)
  vs 2 distribusi. 0 whale RH kita pegang; security BELUM terverifikasi
  (rate limit — wajib cek ulang sebelum pertimbangan entry).
  TAMBAHAN K18 (03/09 siang): $ROBBIE 0xe0eba1B76b73BE7bfA7716b6Ca96f
  724930e2263 — pons_v2 launchpad, 20 hari, liq $126K, holders 4.513,
  24h -8%. Kontrak clean (PonsV2LauncherToken standar). KUALITAS SOSIAL
  TINGGI: followers = batzdu, Byzantine General (Bybit partner), DeeZe,
  AvgJoesCrypto (Blockworks), ppmcghee+beausecurity (Pudgy Penguins),
  FroggyCyborg (bio menyebut @RobbieOnRH = tim inti). TAPI on-chain:
  0 whale besar pegang (AvgJoes/unipcs/change/W2 balance=0), SM feed 0 tx.
  SINYAL UBAH VERDICT: whale mana pun mulai membeli on-chain.
  ✅ K11 VERIFIKASI A/B PERTAMA (03/09 ~12:30, 10 jam data):
  Batch DUMP (02/09 00-12h, gate belum ada): 33 BUY → 29 closed,
  PnL -211,3%, 7W/22L, avg -7,3%/trade
  Batch POST-GATE (03/09 01:41+, K11 aktif): 40 BUY → 18 closed
  +22 open, PnL total +73,7% (semua lapisan gate bekerja)
  DELTA: +285 poin perbandingan langsung — market gate K11(ii)
  TERBUKTI memisahkan entry-dalam-dump vs entry-pasca-pulih.
  Catatan: 10j itu masih pendek utk final verdict, tapi arah jelas;
  n akan terus bertambah otomatis via journal.
  K19 — DIBUKA (02/09 ~23:30): HOLD-WORTHY SCREEN (menemukan token ala
  PONS/CASHCAT utk hold, bukan scalp).
  KARAKTERISTIK TERUKUR dari 2 blue chip (PONS 23/56 whale, CASHCAT 25/56):
    (1) umur 30+ hari, (2) >=10 whale RH memegang, (3) liq >=$2jt,
    (4) vol >=$2jt/hari, (5) holders >=30K, (6) top-10 <25%,
    (7) lolos security penuh (honeypot no, LP locked).
  KANDIDAT PEMANTAUAN: RAM (6 whale, umur 2 hari — "toddler"), PAIR
  (5 whale, 4 hari). Keduanya belum memenuhi umur & liq — pantau
  apakah lolos gradasi dalam 2-4 minggu.
  PIPELINE (proposisi): k17_whale_hunter harian sudah menghitung whale
  count per token → tambah filter gradasi: token dgn whale-count naik
  2 minggu berturut + umur >=14 hari = kandidat hold-watchlist.
  Pertanyaan asal: user "bagaimana mencari token seperti pons/cashcat
  🚨 BUG KRITIS K20 (03/09 ~08:00): CROSS-TOKEN POOL CONTAMINATION —
  discovery menambahkan FAMI dgn pool JINQIAN/FAMI (FAMI = QUOTE token
  di pool itu, base = JINQIAN). Akibat: semua harga FAMI di journal/state
  sebenarnya harga JINQIAN. "TP +2345,9%" = PALSU (harga JINQIAN pump
  $1,83 salah dibaca sbg FAMI). FAMI real: harga $0.16, entry tidak bisa
  ditentukan (tercemar). FIX 3 lapis: (1) fetch pakai quote_token_price
  kalau base != token; (2) discovery symbol dari base token asli;
  (3) fetch me-resolve symbol asli dari token info. Journal FAMI ditandai
  CONTAMINATED-POOL & SELL voided; state pool dikoreksi ke FAMI/USDG.
  179 test passed. Restart live. PELAJARAN: nama pool "A / B" TIDAK
  🔍 K21 — DIBUKA (03/09 ~12:00): EXIT-LATENCY GAP (penemuan USER!)
  PENGAMATAN USER: "setiap open posisi unrealized pasti hijau,
  setiap nunggu TP/SL close pasti realized merah."
  VERIFIKASI (76 exit terukur): valid & sistematis —
  realized lebih buruk dari floating dashboard: 33x (43%, avg -25,4
  poin) vs lebih baik 18x (24%) → rasio 1,8:1. Akar: dashboard floating
  = bar 4h stale (usia rata2 8,1j saat exit, median 2,8j; 59% exit
  terjadi dgn bar 2-4j basi). Exit bar-based baru bereaksi SETELAH
  harga jatuh; dashboard menampilkan MASA LALU, realized = SEKARANG.
  HUBUNGAN: sama akar dgn gap MFE→exit K16/K12 (trailing balik
  ~20-24% dari peak) & kasus K13 (0x714442 -38,7% vs SL -15%).
  OPSI YANG DIKEMUKAKAN KE USER (belum diputuskan):
    (a) biarkan — konsisten backtest; (b) live-price trail per cycle
    (seperti K13 utk SL, extend ke trailing); (c) bar 1h utk exit.
  REKOMENDASI ASSISTANT: (b) paling seimbang — sudah ada K13
  infrastruktur (live px per cycle), extend ke trailing = perubahan
  kecil. Tapi tunggu data K8 live-vs-bar 3-5 hari utk ukur berapa
  yang bisa diselamatkan; kelemahan (b): wick bisa memicu exit prematur.
  KARAKTER PENEMUAN: user menangkap pola via pengamatan dashboard —
  ✅ KEPUTUSAN USER (03/09): "ya biarkan saja sesuai backtest" —
  PILIHAN (a). Tidak ada perubahan exit logic. Exit-latency gap diterima
  sebagai karakter strategi (konsisten bar-based backtest). K21 status:
  DITUTUP sebagai kajian tanpa aksi — temuan tetap terdokumentasi utk
  konteks: jika suatu saat ingin evaluasi ulang, data K8 live-vs-bar
  terus terekam per jam. K21 bisa dibuka lagi kapan pun user mau.
  auditnya mengkonfirmasi 1,8:1 bias. Pola ini ADALAH biaya struktural
  📊 K8 EVALUASI D_MIGRATED n=50 (03/09 ~12:45, syarat n>=30 TERPENUHI):
  ENTRY: 50 total → 34 closed + 16 open
  CLOSED: sum -218,4% | 7W/27L (WR 21%) | avg win +17,2% | avg loss -12,5%
  EXIT TYPE: SL n=11 avg -14,6% | trailing n=23 avg -2,5%
  MFE closed +813% vs exit -218% → 127% menguap (K21 signature!)
  SPLIT: entry dump -41% (3W/13L) | post-gate -55% (2W/4L, n kecil)
  OPEN 16 posisi: floating +194,6% (10 hijau tebal: 0x5d2514 +49,6%,
  PONS +26,7%, CASHCAT +22,6%, dst)
  EV NET D_MIG (closed+open): -23,8% ≈ -238 USD/1k = -0,5%/entry
  
  TEMUAN KUNCI:
  1. Entry D TIDAK masalah — 16 open +194,6% membuktikan demand entry bagus
  2. Pembunuh = EXIT LATENCY (K21): MFE +813% menjadi exit -218%
  3. Trailing 20% bar-based memberikan balik paling parah di D
  4. WR 21% ttp EV netral-mirus karena avg win > avg loss — tapi
     MFE yang menguap jauh lebih besar dr kerugian SL
  
  REKOMENDASI (menunggu keputusan user, perubahan strategi):
  Dua kandidat dgn dampak terbesar berdasar data:
  A. Trailing dgn live-price check per cycle (extend K13 ke trailing)
     → mengejar 127% MFE yang menguap; risiko wick-exit
  B. Trailing 20% → 15% utk D_MIG saja (peak capture lebih awal)
     → data K12 micro sudah menunjukkan TP-awal menang di micro;
     D mungkin beda (peak lambat: median 3-4 bar)
  C. Pertahankan — evaluasi ulang saat 16 open menutup (1-2 hari)
  → ✅ KEPUTUSAN USER (03/09 ~13:00): PILIHAN C — tunggu 16 open
     menutup. Anggap eksperimen alami: apakah floating +194,6%
     bertahan sampai exit, atau menguap juga? Hasil = bukti penuh
     utk opsi A/B. Target evaluasi: saat >=12 dari 16 posisi closed
     (estimasi 1-2 hari, bar 42 max).
     → biarkan angka bicara: kalau open +194% menguap jadi +/-,
     itu bukti tambahan utk A/B
  cadence bar-4h, bukan bug.
  menjamin base = A — selalu cek relationships.base_token.
  BUG-FIX 03/09: "'>=' not supported float NoneType" berulang di
  0xbf3bb8/0xd33c8f — bar 4h fetch mengandung field None →
  ExitOnly max(trail_peak, bar.high) crash. Guard ditambah di engine
  loop (bar dgn field None di-skip). 179 test passed, restart live.
  yang layak hold?" — jawaban: hold-worthy = bukti bertahan + konsensus
  whale, diukur harian oleh K17 (bukan firasat).
  SECURITY CHECKLIST VALIDASI (02/09 malam, 2 kasus user):
    PEPETO 0x63D5661d...: honeypot TRUE + top10 72,1% + LP tidak lock +
    not opensource + GMGN alert = SCAM 🔴 (5 red flags)
    JINQIAN 0xe81880c1...: honeypot no + top10 7,9% + LP LOCKED + tax 0 =
    kontrak hijau, TAPI umur 2,9j + 1h -68,9% pasca pump +1.125% = pump-
    dump organik, jangan masuk saat crash 🔴 (kontrak aman ≠ entry aman)
  POLA: kontrak hijau ≠ aman dibeli; cek juga umur, momentum, dan posisi
  dalam siklus pump. Checklist security = filter pertama, bukan terakhir.
- **Status**: DITUTUP sementara — menunggu data, bukan menunggu ide.
- **Status**: DITUTUP sementara — menunggu data, bukan menunggu ide.

### K244 — Vonis floor mcap all-regimes SOL (`mcap_floor_all_regimes=False` hanya di trenches-solana) — PREREGISTER 08/12
- **Konteks**: floor $500k dimatikan di repo SOL sejak 28/11 (paket eksperimen K202).
  Vonis K202 07/12 HANYA menutup gate dump global — floor-SOL belum divonis → kajian ini.
- **Preregister**: `trenches-solana/docs/preregister_k244_floorsol_vonis_0812.md`
  (kriteria dipatok 08/12 SEBELUM lihat hasil: pertahankan OFF bila sub-floor
  Σ ≥ +$50 & PF ex-top1 ≥ 1,0 & n SELL ≥ 20; ON-kan ulang bila Σ ≤ -$100 atau
  WR < 40% & n ≥ 30; zona abu = perpanjang maks 7 hari lalu default ikut RH).
- **Baseline n 08/12**: 183 BUY post-eksperimen → sub-floor 122 (68 sub-100k +
  54 di 100-500k), pembanding ≥500k = 61.
- **Batas vonis**: 21/12/2026 atau n SELL sub-floor ≥ 40 (mana duluan),
  eksekusi manual dari jurnal (mcap wajib FIFO mcap ENTRY), hasil →
  `vonis_k244_floorsol_<tanggal>.md`.
- **UPDATE 08/12 — INTERIM VONIS: ZONA ABU** (`vonis_k244_floorsol_0812.md`):
  sub-floor n=122 WR 43% Σ +$14 PFx1 0,97 (tetap-OFF ✗, ON ✗). PENTING:
  komparator ≥500k justru terburuk (-$307, PF 0,60) — counterfactual floor-ON
  -307$ vs aktual -294$: floor tidak menyelamatkan apa-apa. Perpanjangan
  TUNGGAL s/d 15/12 (floor tetap OFF); cron one-shot no_agent rerun
  `k244_vonis.py` 15/12 09:00. Masih abu → default ikut RH (floor ON).
- **Status**: MENUNGGU VONIS FINAL 15/12.

## Bukti implementasi 01/09
- `src/regime/base.py`: OpenPosition + mfe_pct/mfe_bars/entry_cost_pct; _update_mfe
  dipanggil di semua exit-loop; _exit bawa ctx bars_to_mfe/mfe_pct/entry_cost_pct.
- `src/regime/engine.py`: journal 19 kolom (migrasi header in-place, data lama utuh);
  estimate_cost_pct(); cost di-set saat BUY (ke pos) & SELL (ke ctx).
- Test: tests/test_regime_v2_cost_mfe.py (8 test). Full suite 126 passed.
- Restart live: kill tree lama (22844→14372→24676), start RUN_REGIME.bat baru,
  14 posisi ter-restore, header journal terverifikasi 19 kolom.
