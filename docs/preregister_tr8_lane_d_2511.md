# PRE-REGISTER Promosi TR8 → Lane D — 25/11/2026

Deklarasi mengunci definisi & kriteria SEBELUM flag dipasang, sesuai disiplin
K121/K126 (deklarasi dulu, aktivasi belakangan, ambang tidak boleh di-tune
terhadap data). Melanjutkan usulan K173 (12/11) yang statusnya USAHa, belum
dipasang. Dokumen ini = versi final yang menunggu keputusan operator.

```python
# PRE-REGISTER — Promosi TR8 shadow-exit ke lane D (engine 4663)
# Dibuat: 2026-11-25 (bukan dari pencarian ambang baru; semua angka dari
# tools/shadow_exit_report.py + replay net-lot, dibekukan di sini)
# Status: USAHA — flag TIDAK di-flip. Aktivasi hanya oleh keputusan operator.
#
# == DEFINISI TERKUNCI ==
# TR8 = trailing 8% dari puncak harga live (live <= peak * 0.92), definisi
#   identik dgn trigger shadow yang sudah diukur forward sejak 13/10
#   (src/regime/shadow_exit.py, DEFAULT_TRAILS[0]).
# Cakupan: HANYA lane D (D_MIGRATED). C / B / DEAD TIDAK diubah
#   (d_trail_pct=10 tetap utk regime lain).
# Mekanisme pemasangan: 1 flag baru `d_trail8_promoted: bool = False`
#   di src/regime/config.py. True = lane D pakai trail 8%.
# Rollback: flag False + restart engine (1 flag, tanpa perubahan lain).
#
# == BUKTI YANG DIKUNCI (refresh 25/11, n bertambah sejak K173) ==
# TR8 semua:  n=67 net=+$1.789  menang 55/67 (82%)  medΔ +1,6pp
# TRAIN:      n=33 net=+$1.298  menang 28/33         medΔ +2,4pp
# OOS:        n=34 net=+$492    menang 27/34         medΔ +0,9pp
#   (cut split-waktu 21/10 20:33; tanda selisih SAMA di dua half → OOS konsisten)
# Buang top-3 hemat: n=64 net=+$946 → bukan 1-token lucky.
# Winner >+15% yang terpotong TR8: praktis nol (kasus 08/11 would -5,5% vs
#   actual +10,0% = satu-satunya rugi terukur, -$78).
# Per-regime (K173, 12/11): D +$1.171 (29/35) · C +$285 · DEAD +$325 ·
#   B -$116 (artefak pairing, terkoreksi manual).
#
# == NOMFE DITOLAK DARI PAKET INI (outlier-check P3, dihitung 25/11) ==
# NOMFE matched n=48 medΔ +2,5pp (menyempit dr +4,6pp di K173 — konfirmasi
# kecurigaan K173). 5 kasus terburuk: actual pulih 12–23pp di atas harga
# would-exit (0xb0788f -23,2pp; 0x559b42 -14,3pp; 0x4eb990 -12,1pp).
# → NOMFE memotong posisi yang sempat "mati" lalu pulih. TETAP shadow-only,
#   TIDAK dipromosikan bersamaan (sesuai prasyarat K173).
#
# == KRITERIA EVALUASI PASCA-PROMOSI (terkunci, diukur saat n>=30) ==
# Cohort: close lane D dengan exit TRAIL setelah flag ON, era param sama.
# 1. n >= 30 close lane D pasca-promosi (sebelum itu: tanpa vonis).
# 2. LULUS jika: med outcome TRAIL lane D > baseline -2,3% (K169) DAN
#    Σ net cohort >= $0 vs counterfactual trail-10 (dihitung replay).
# 3. GAGAL jika: med outcome <= baseline ATAU Σ net < $0 → rollback flag
#    False + restart, TANPA mengubah ambang 8% (ambang tidak di-tune).
# 4. OOS split-waktu cohort baru wajib satu arah sebelum vonis final.
# 5. Selama evaluasi berjalan: JANGAN menumpuk overlay K169/K170 di lane D
#    (baseline harus bersih); K169/K170 tetap lane lain.
#
# == PRASYARAT PRA-FLIP (status 25/11) ==
# [x] P1 K159c fix terverifikasi: regime_shadow_ind_entry.jsonl 6 baris,
#     regime_shadow_ind_exit.jsonl 32, regime_shadow_bs_entry.jsonl 16 —
#     jsonl entry-lane mengalir lagi (terakhir 22–26 jam lalu), BUY hidup
#     (5 BUY 7 hari terakhir).
# [ ] P2 Backlog commit — working tree MASIH KOTOR (config.py, engine.py,
#     shadow_ind_entry.py, shadow_ind_exit.py modified + K185/K186 docs
#     untracked). WAJIB commit dulu supaya rollback per-flag tidak
#     tercampur diff besar. <-- SATU-SATUNYA YANG MENAHAN
# [x] P3 NOMFE outlier-check selesai (blok di atas) → NOMFE keluar dari paket.
```

## Ringkasan operator

- **Yang diputuskan:** flip 1 flag `d_trail8_promoted=True` (lane D saja, trail 8%) → restart engine → ukur cohort n≥30 dgn kriteria terkunci di atas.
- **Risiko terukur:** sampel saat ini memperkirakan hemat ≈ +$0,9–1,8k/67 event; kerugian terburuk teridentifikasi cuma -$78 (satu winner terpotong).
- **Rollback:** 1 flag + restart, tanpa efek samping ke lane lain.
- **Penghalang tunggal:** P2 — commit backlog dulu (K185/K186 + file modified), baru flag boleh di-flip.
- **Apa yang TIDAK diputuskan:** NOMFE (tetap shadow), gate entry apa pun (semua status quo D1), no-chase-ATH (pre-register terpisah 17/11, tunggu n≥30).
