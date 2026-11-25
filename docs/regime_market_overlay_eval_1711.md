# Evaluasi Overlay Market-Regime & Cycle-Score — 17/11/2026

**Status:** analisis read-only (jurnal engine 4663 + CoinGecko keyless). State engine tidak disentuh.
**Metode:** 587 BUY → 576 pasangan BUY→SELL matched FIFO per token (jurnal `logs/regime_journal.csv`, span 31/08–16/11/2026, 78 hari). Outcome = `outcome_pct` jurnal (n=576, WR 32,5% agregat).
**Prinsip:** point-in-time ketat — semua skor dihitung hanya dari data ≤ t (skor pasar pakai t-1 close harian; skor siklus pakai harga jurnal ≤ ts entry). Tanpa look-ahead.

---

## A. Overlay market-regime makro (hipotesis: PF 0,90 terjadi di kondisi pasar tertentu?)

Skor proxy = BTC trend structure saja (kalkulator asli `crypto-regime-analyzer`, data CoinGecko 365d; komponen drawdown/vol tak tersedia point-in-time untuk mayoritas periode — data mulai 18/11/2025).

| Bucket skor t-1 | n | WR% | PF | avg% | n≥30 |
|---|---|---|---|---|---|
| RISK-OFF (<40) | 152 | 38,2 | 0,91 | -1,05% | ✅ |
| NEUTRAL (40-79) | 147 | 28,6 | 0,94 | -0,80% | ✅ |
| RISK-ON (≥80) | 277 | 31,4 | 0,87 | -1,72% | ✅ |

**Sanity split-waktu (median ts):** arah tak konsisten (half-1: OFF 0,91 / NEU 0,97 / ON 0,76; half-2: NEU 0,72 / ON 0,90).
**Confounder terdeteksi:** komposisi bucket ≈ proxy periode kalender (OFF = 31/08–04/09, ON = 11/09–23/10) yang juga = era engine berbeda (K23→K56→…). Perbandingan antar bucket ikut membandingkan versi engine.

**VONIS A: HIPOTESIS DITOLAK.** Engine rugi di semua kondisi pasar; rentang PF antar bucket 0,87–0,94 tanpa konsistensi antar-waktu. Gate market-regime tidak layak dipasang. PF 0,90 adalah masalah internal engine/strategi, bukan kondisi pasar. Konsisten dengan: vonis LP playbook 01/11 (exec cost 99% rugi) dan eval K186.

**Status engine (terverifikasi 17/11 14:33 UTC):** engine AKTIF memindai — baris jurnal terakhir 68 menit lalu, 63–350 baris/hari sepanjang 7 hari terakhir, tanpa hari mati. Mode saat ini = entry ter-gate total (0 BUY hari ini; semua kandidat SKIP: mcap < floor $500k K122, vol_ratio < 1,0). Catatan "parkir" pada eval 16/11 berarti "entry ditahan gate", BUKAN proses mati.

---

## B. Cycle-score per token (hipotesis: struktur tersembunyi di dalam agregat?)

Skor per token dari data token sendiri di jurnal (median 17 titik harga/token): trend proxy (harga vs SMA3/SMA7-nya sendiri) + posisi siklus (drawdown dari peak berjalan) + vol_ratio crowding (kontrarian di ekstrem). Bobot rata. 254/576 tak ter-skor (histori <4 titik) → sampel efektif 322.

| Bucket siklus saat entry | n | WR% | PF | avg% | Median dd entry | n≥30 |
|---|---|---|---|---|---|---|
| RENDAH (<40) — washout dalam | 163 | 31,9 | **1,27** | **+2,84%** | -68,9% | ✅ |
| TENGAH (40-79) — pullback | 133 | 36,1 | **1,08** | +0,85% | -14,3% | ✅ |
| TINGGI (≥80) — di ATH sendiri | 26 | 30,8 | **0,76** | -2,21% | 0,0% | ❌ |

**Mekanisme terverifikasi:** median drawdown entry per bucket benar-benar terpisah (-69% / -14% / 0%) — skor mengukur tipe entry, bukan noise.

**Sanity split-waktu: TIDAK KONSISTEN** — RENDAH: PF 1,79 (half-1) → 0,89 (half-2); TENGAH: 0,68 → 1,95; TINGGI: n=16/10, n<30 di kedua half.

**VONIS B: STRUKTUR NYATA TAPI BELUM BOLEH JADI GATE.** Split-waktu gagal konsisten → menurut aturan OOS, tidak layak dieksekusi. Nilainya sebagai peta:

1. **Entry washout-dalam (RENDAH) = satu-satunya populasi PF > 1** → domain natural strategi Post-Pump Reclaim yang sudah dijalankan. Ini bukan strategi baru; ini justifikasi kuantitatif strategi lama.
2. **Entry di ATH sendiri (TINGGI) = populasi terburuk (PF 0,76, avg -2,21%)** meski n kecil. Kandidat gate "no-chase-ATH" untuk uji berikutnya — dengan pre-register sebelum n mencukupi, bukan aktivasi dini (pelajaran K126).
3. Ketidak-konsistenan split-waktu kemungkinan besar dipengaruhi perubahan parameter antar era (K30/K54c: trailing 15%→20%, SL -35%, TP +40%) — per-era re-vonis tetap prasyarat (satu domain dengan eval K186: n≥30 per bucket per era).

---

## C. Keterbatasan metodologi (jujur, jangan dianggap lebih dari ini)

1. **Proxy kasar:** skor siklus dari harga jurnal (event-driven, bukan bars 4h TokenState). Versi proper = hitung ulang dari bars 4h yang disimpan engine.
2. **Skor pasar hanya 1 komponen** (BTC trend) — drawdown/vol, funding, breadth tak tersedia point-in-time keyless untuk periode Ags–Nov.
3. **Era engine bercampur** — 78 hari sampel mencakup banyak revisi parameter (K23 s/d K163+). Semua perbandingan lintas bucket ikut mencampur era.
4. **FIFO pairing** — asumsi matching BUY→SELL per token; jika ada posisi paralel per token dengan sizing beda, pairing bisa geser (jurnal tidak menyimpan posisi-id per trade).

---

## D. Hasil portofolio shadow (inventarisasi 17/11 — lampiran eval 19/11)

16 instrumen shadow aktif di `logs/` (semua read-only, tidak mengubah keputusan engine). Verdict via tools resmi:

### D1. Shadow BLOCK gate entry — `shadow_blocked_report.py` (766 kandidat, lot $100, T+24j & T+72j)

| Gate | T+24j avg | T+72j avg | TRAIN→OOS | Vonis |
|---|---|---|---|---|
| CDIST (C distance) | -9,1% (net -80pp) | -23,1% | konsisten | ✅ GATE BENAR |
| MKT (mcap dump -3%) | -7,9% (net -346pp) | -20,4% | -9,1%→-5,8% konsisten | ✅ GATE BENAR |
| BVR (vol_ratio <1,0) | -5,2% | -11,3% | -6,2%→-2,7% konsisten | ✅ GATE BENAR (4/4 strata bs_h1×vr rugi) |
| GMGN security | n=7 kecil | — | — | menunggu n |

Robustness: buang token teratas → tetap net negatif semua gate (tidak bergantung satu winner).

### D2. Shadow K114 dump-bar/reject-window — `_k114_counterfactual.py` (27 trade: 12 blok / 15 lanjut)

TRAIN: blok menghindarkan **+$363** ✅ · OOS: blok menghindarkan +$314 tapi yang dilanjutkan **+$61** (n=4/6, tipis). Gate kadang memblokir winner (+34%, +47%). **VONIS: MERAGUKAN — cohort OOS belum cukup; jangan longgarkan, jangan perketat.**

### D3. Shadow EXIT (rule bayangan vs live) — `shadow_exit_report.py` (242 trigger, 208 match SELL nyata)

Rule bayangan (NOMFE, TR8/TR10/TR12) **konsisten unggul +1,3 s/d +4,0 pp** dari exit live; OOS satu arah (TRAIN +3,6pp / OOS +2,0pp). Hemat bayangan kumulatif ~$5.775. **Kandidat pelonggaran exit paling menarik — layak dibawa ke eval sebagai kandidat uji** (per-aturan detail di output tool).

### D4. Shadow infrastruktur — C3 on-chain & latency

- **C3 on-chain price** (`c_onchain_shadow_report.py`): 3.353 sampel, median dev HARD **+0,019%** (sqrt-vs-tick +0,005%). FAIL 866 = quote non-ETH/USDG (fail-closed by design). **Implikasi: gate dev>2% (K98) belum perlu diaktifkan** — deviasi riil minuscule.
- **Latency probe:** 28.763 baris, median dev proxy harga 0,28pp → instrumen pengukur exit per-bar sah.
- **floor_alt** (alternatif floor mcap $500k): 10 kandidat $145k–465k tercatat, menunggu outcome — n terlalu kecil untuk vonis pelonggaran floor.

### Kesimpulan shadow

1. **4 gate blok entry terbukti benar** — jangan ada pelonggaran CDIST/MKT/BVR sekarang.
2. **1 kandidat pelonggaran exit menonjol** (rule bayangan unggul konsisten) → agenda eval.
3. **1 gantungan terbuka** (K114) → tunggu cohort.
4. **C3 menjawab pertanyaan on-chain**: harga bot ≈ harga on-chain, gate deviasi tidak perlu.

---

## E. File bukti (lokal, %LOCALAPPDATA%\Temp\regime_hist\)

- `matched_pairs.json` — 576 pasangan BUY→SELL + skor pasar t-1
- `buy_trend_scores.json` — skor BTC trend per BUY
- `cycle_scores.json` — skor siklus per BUY (322 ter-skor)
- `btc_365d.json` — cache CoinGecko (fetch 17/11/2026)
- Skrip reprodusibel: `join_regime.py`, `cycle_join.py`, `dd_check.py`, `sanity.py`

## Keputusan yang diminta dari eval gabungan 19/11

> **Koreksi konteks (17/11):** engine 4663 AKTIF memindai (jurnal mengalir harian), hanya entry-nya yang ter-gate total. Karena kandidat terus tercatat point-in-time di jurnal, keputusan 2 dan 3 bisa dieksekusi sekarang — sampel bucket TINGGI terkumpul lebih cepat dari perkiraan awal.

1. Terima vonis A (gate market-regime ditolak untuk engine 4663) — tidak butuh tindakan.
2. Putuskan nasib kandidat gate "no-chase-ATH": pre-register definisi + ambang, uji saat n TINGGI ≥30, aktivasi hanya jika OOS konsisten. **Bisa dimulai sekarang** — kandidat baru terus mengalir ke jurnal.
3. Anggarkan pekerjaan versi proper (rekonstruksi skor siklus dari bars 4h TokenState) — atau tandai backlog. Karena engine aktif, opsi anggarkan kini lebih realistis: setiap hari jurnal menambah data yang bisa langsung di-skor ulang.
4. **(Baru — dari Bagian D)** Pertimbangkan uji exit-rule bayangan terbaik (D3: TR8/NOMFE unggul konsisten) sebagai kandidat perubahan exit — satu-satunya area di mana shadow menyarankan PERUBAHAN, bukan status quo. Sesuai disiplin: pre-register + OOS split-waktu sebelum aktivasi.
5. **(Baru — dari Bagian D)** Konfirmasi status quo gate entry: jangan longgarkan CDIST/MKT/BVR (D1 semua GATE BENAR); K114 ditahan sampai cohort OOS cukup (D2); gate dev>2% on-chain tidak diperlukan (D4).
