# PREREG K241a — Refresh holders saat entry lane C (RH / trenches-playbook-bot)

Tanggal: 07/12/2026 · Status: DITULIS SEBELUM patch & restart · Jenis: perbaikan sumber data + uji gate ulang

## Latar belakang (K240d, selesai hari ini)

Vonis prereg K240d: **F2 `holders_delta > 0` GUGUR dipasang sebagai gate C.**
Alasan bukan OOS-nya (mekanik OOS lolos: blokir -$64,35, nol winner terblokir), tapi:

1. TRAIN gagal kriteria terselamatkan ≤50% (rescued +$22,22 = 76% dari blocked -$29,42).
2. **Fitur terbukti STALE di sumber**: audit jurnal menemukan Δ identik berulang —
   0x717d38 hd=81 beku di 6 event (06→07/12), AMD[SM] hd=609 beku 03→07/12,
   0x4f5bd1 hd=329 beku 01/12, 0xbcc08d hd=0 beku 3 event. Pola sama dgn alasan
   K209 (30/11) mematikan fomo band: "gate memakan snapshot holders_delta STALE".
3. Dampak: 2 loser OOS terbesar (AMD[SM] -$51,76 + 0x717d38 -$99,11 = **61% dari
   rugi OOS -$247,38**) punya hd>0 (stale) → gate hd>0 membuta terhadap mereka.

## Akar masalah (engine.py, blok holders history di fetch_token_state ~baris 2353)

Snapshot holders hanya di-fetch saat `len(prev_holders) < 6` ATAU `_near_momentum(st)`.
`_near_momentum` = vol_expanding AND liq_rising AND NOT holders_rising. Token
C_POSTPUMP justru jarang memenuhi ini → history beku → Δ3-titik konstan berhari-hari.

## Perubahan (K241a) — perbaikan sumber, BUKAN gate baru

1. **Config flag baru** (`config.py`): `c_holders_refresh_enabled: bool = True`,
   `c_holders_refresh_max_age_s: float = 1800.0` (30 menit).
2. **Engine**: tepat sebelum `strat.on_bar(bar)` di loop utama (satu titik, sebelum
   event apa pun), bila regime token = C_POSTPUMP, TIDAK ada posisi terbuka pada
   strategi, dan umur snapshot holders terakhir (st.holders_ts) > max_age →
   `_fetch_holders(tok_addr)` 1×. Hasil: append ke `st.holders_history`
   (dedup bila nilai sama + umur > max_age; list dipangkas [-11:]), update
   `st.holders_ts`. Umur snapshot disimpan `ctx["holders_age_s"]` di baris jurnal
   (kolom aditif via `_journal_append_columns`, kolom kosong untuk baris lama).
3. **NOL gate baru.** Semua gate C tetap seperti semalam (night K92, floor K226,
   K89, K84, K123). Perubahan ini hanya membuat `holders_delta` segar di baris
   BUY C berikutnya + menyembuhkan pemakai lain (classifier, exit-context,
   shadow K225/K218 yang membaca holders_history).

## Biaya kuota (jelas-jelas dihitung)

- Trigger hanya: regime C + tanpa posisi + snapshot >30 menit. N≈3-8 BUY C/hari
  (rekap K240: n=19-22 C closed/hari, BUY intent lebih sedikit) + kandidat C
  aktif. Worst case tambahan ~5-10 call Birdeye/hari (fallback GMGN kuota
  terpisah). Kecil vs budget yang sudah dipakai K212/K210 (cache 6j).
- Pacing aman: fetch dijalankan SEBELUM `time.sleep(_fetch_gap_s)` akhir iterasi
  (tetap satu sleep per token), tanpa sleep tambahan; gagal → fail-open
  (history tidak diubah, holders_age_s tetap tumbuh).

## Uji pasca-deploy (buta waktu, nol API ekstra untuk evaluasi)

V1 (perbaikan terukur): setelah ≥5 BUY C baru, hitung duplikasi Δ antar event
token yang sama pada jendela pasca-restart. **LOLOS jika 0 pasangan Δ identik**
(selisih ts > 30 menit). Basis lama: 6 token bermasalah dalam 10 hari.
V2 (uji ulang F2 dgn data segar): setelah n≥30 BUY C pasca-restart, jalankan
vonis prereg K240d yang sama (blokir ≤ -$20 DAN rescued ≤ 50% di TRAIN; OOS
yang menentukan) dgn split-waktu. Diputuskan lewat script terpisah — bukan di
docstring ini.

## Rollback

`c_holders_refresh_enabled=False` + restart engine (1 flag). Nol perubahan gate.
