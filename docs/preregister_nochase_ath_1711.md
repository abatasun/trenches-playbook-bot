# PRE-REGISTER Gate No-Chase-ATH — 17/11/2026

Deklarasi ini mengunci definisi & ambang SEBELUM data baru dikumpulkan, sesuai aturan pre-register (pelajaran K121/K126: deklarasi dulu, aktivasi belakangan, ambang tidak boleh di-tune terhadap data). Salinan blok terkunci juga tertanam di header skrip probe.

```python
# PRE-REGISTER — Gate No-Chase-ATH (engine 4663)
# Dibuat: 2026-11-17 (sebelum data baru dikumpulkan; mengunci definisi & ambang)
# Status: DEFINISI SAJA — TIDAK diaktifkan di engine. Aktivasi butuh: n>=30 + OOS konsisten.
#
# == DEFINISI TERKUNCI ==
# Skor siklus entry dihitung point-in-time dari data token sendiri:
#   S = rata(trend_proxy, cycle_pos, vol_crowding)
#   trend_proxy  : 50 + clip((SMA3-SMA7)/SMA7*400, -50, 50) + (15 jika price>=SMA3 else -15)
#   cycle_pos    : dd dari peak berjalan (peak = max harga <= t): >-5%->85, >-15%->65,
#                  >-35%->45, >-60%->25, else 10
#   vol_crowding : vol_ratio terakhir: <0.5->25, <0.9->55, <=1.5->75, <=3.0->55, else 25
#                  (tanpa data vol_ratio: komponen di-skip, rata 2 komponen)
# GATE: SKIP entry bila S >= 80 EKUIVALEN dengan kondisi eksplisit berikut (agar bisa
# diaudit tanpa menghitung skor penuh):
#   G1: price >= 0.90 * peak_berjalan (dd > -10%), DAN
#   G2: price >= SMA3 token sendiri (trend komponen >= 65), DAN
#   G3: vol_ratio terakhir > 1.5 (crowding hangat ke atas)
# Semua tiga HARUS benar untuk SKIP. Satu saja gagal -> gate tidak menahan.
# Tiga syarat itu dipilih dari DEFINISI bucket TINGGI yang sudah terbit di
# docs/regime_market_overlay_eval_1711.md (dd > -10% & di atas MA & vol tinggi),
# bukan dari pencarian ambang terbaik pada data.
#
# == KRITERIA AKTIVASI (terkunci) ==
# 1. n bucket TINGGI >= 30 posisi closed BARU (setelah tanggal dokumen ini, era param sama).
# 2. PF bucket TINGGI < 1.0 pada cohort baru tersebut.
# 3. OOS split-waktu cohort baru: arah konsisten (dua half sama tanda simpangan thd cohort lain).
# 4. Aktivasi hanya oleh keputusan user (eval), bukan otomatis.
# Jika kondisi tidak terpenuhi pada n=30: gate dibuang (bukan ambang diubah).
#
# == INSTRUMEN (dipasang read-only, tanpa mengubah keputusan engine) ==
# Skrip: scripts/nca_probe.py — menghitung G1/G2/G3 utk tiap kandidat entry jurnal baru,
# mencatat ke logs/nca_probe.jsonl: {ts, token, dd, above_sma3, vol_ratio, gate_hit, would_skip}
# Probe TIDAK mengubah perilaku engine (hanya observasi). Audit: hitung what-if PF cohort
# yang akan ter-skip, bandingkan dengan definisi di atas.

```

## Ringkasan operator
- **Gate (jika nanti diaktifkan):** SKIP entry bila G1 (harga >= 90% peak berjalan) DAN G2 (di atas SMA3 sendiri) DAN G3 (vol_ratio > 1,5) — ketiganya sekaligus.
- **Status: OFF.** Probe hanya observasi (jsonl), tidak mengubah keputusan engine.
- **Aktivasi butuh 4 kondisi terkunci di atas** (n≥30 baru, PF<1,0, OOS konsisten, keputusan user).
- **Gagal kriteria pada n=30 → gate dibuang, ambang TIDAK diubah.**

## Verifikasi probe (17/11, retroaktif atas 587 BUY historis)

- `scripts/nca_probe.py` dijalankan dry-run + penuh: **587 BUY ter-probe, 15 gate-hit (2,6%)**.
- Instrumentasi: `logs/nca_probe.jsonl` (append; kolom ts/token/price/peak/dd_pct/above_sma3/vol_ratio/g1-g3/would_skip).
- What-if eksploratif (bukan dasar aktivasi): outcome 15 posisi gate-hit = **PF 0,41, avg -5,15%** — populasi yang akan ter-skip memang terburuk. Konsisten dengan bucket TINGGI (PF 0,76) karena definisi gate lebih ketat dari skor.
- Angka retroaktif ini TIDAK mengubah ambang — hanya bukti probe bekerja dan arah benar. Aktivasi tetap butuh cohort BARU n≥30 + kriteria terkunci.
