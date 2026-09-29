# Audit Kepatuhan PDF vs Regime Engine — 29/09/2026 (versi D:)

Pengganti `pdf_vs_regime_engine_audit.md` (31/08, tertinggal di C:\.cursor\...
— tree C: diblok distribusi). Versi lama berhenti di skor 14/17 (3 gap).
Audit ini diverifikasi ulang baris-per-baris terhadap kode D: aktif, bukan
dari ingatan, dan menutup ketiga gap tersebut.

## Skor: 17/17 konsep strategi terpenuhi

| Regime | Skor | Status |
|---|---|---|
| A EARLY | 7/7 | ✅ 3-tranche kembali (E1/E2/E3) |
| B MOMENTUM | 5/5 | ✅ holders ↑ jadi syarat + blok anti-fallback |
| C POST-PUMP | 6/6 | ✅ distribusi Type-2 jadi gate eksplisit |
| D MIGRATED | 3/3 | ✅ bersih (catatan data di bawah) |

## A. EARLY DISCOVERY — 7/7

| Konsep PDF | Implementasi (kode D:) | Status |
|---|---|---|
| Bab 5: proof of demand (pump≥100%) | `early_pump_pct=100` (regime/config.py) | ✅ |
| Bab 7: retrace ≥30% dari peak | `early_retrace_pct=30` | ✅ |
| Bab 7: absorption = no new low | `early_absorb_bars=8` | ✅ |
| Bab 8: entry di RECLAIM | `reclaim_level = low_since × 1.10` (strategies_v2.py) | ✅ |
| Bab 8: entry 3 tahap E1/E2/E3 | `tranche_capital=[0.40,0.30,0.30]`; E1 reclaim, E2 retest (≤ level×1.05), E3 new high ×1.03 — `test_regime_v2_early_tranches.py` | ✅ FIXED (gap A-1) |
| Bab 8: TP bertahap | `early_tp_pct=(40,80,150)` | ✅ |
| SL frozen | `early_sl_pct=-25` (K68: -35 terlalu dalam utk age<7d — keputusan data, bukan deviasi PDF) | ✅ |

## B. MOMENTUM CONTINUATION — 5/5

| Konsep PDF (bab 24 #2 + 3-B) | Implementasi | Status |
|---|---|---|
| Volume ↑ | `vol_expanding()` (3 bar > avg×1.2) | ✅ |
| Holders ↑ | `holders_rising()` di `classifier.py:40` — syarat wajib, flat ≠ naik (`test_regime_v2_holders.py`) | ✅ FIXED (gap B-1) |
| Liquidity ↑ | `liq_rising()` (2 bar naik) | ✅ |
| Smart wallets aktif | K28 `_fetch_smartmoney_flow()` (gmgn-cli, window 6h, fail-open) — observasional, bukan gate, sesuai keputusan pas audit (SM rawan false-positive) | ✅ FIXED (gap B-2) |
| Price reclaim | `close_near_peak(90%)` | ✅ |

Ekstra melampaui PDF: fallback B diblokir kalau holders **terbukti turun**
≥3 titik → dipaksa ke C (classifier.py:59-62). PDF minta holders ↑ wajib;
implementasi menegakkannya bahkan di jalur fallback.

## C. POST-PUMP — 6/6

| Konsep PDF | Implementasi | Status |
|---|---|---|
| Bab 3-C: tidak murah hanya karena -45% | butuh absorb + reclaim | ✅ |
| Bab 7: absorption definition | `c_absorb_bars=3` (4h) | ✅ |
| Bab 8: entry setelah reclaim | absorb→reclaim | ✅ |
| Param per kelas mcap | major 15%/micro 30% retrace | ✅ |
| Bab 13 Type-3 death dip ditolak | vol_collapsed → DEAD | ✅ |
| Bab 13 Type-2 DISTRIBUTION eksplisit | `lower_high_count ≥2 → distribution_blocked` → SKIP entry dgn pesan "bab 13 Type-2" (`test_regime_v2_distribution.py`) | ✅ FIXED (gap C-1) |

Bukti produksi (audit_regime_1109.md): gate distribusi menolak **211 entry
dalam sehari** — gate paling produktif dari semua gate.

## D. MIGRATED — 3/3

| Konsep PDF (bab 3-D) | Implementasi | Status |
|---|---|---|
| "Bukan setiap graduation dibeli" | demand filter 3 bar | ✅ |
| Demand bertahan | close ≥95% migration price | ✅ |
| Microstructure beda → setup beda | regime terpisah + param sendiri | ✅ |

## Keterbatasan data (bukan gap strategi)

Flag `migrated` di Robinhood Chain belum ada sumbernya — Gecko RH tidak
expose atribut migration seperti Pump.fun. Regime D kosong sampai flag
tersedia. Strategi sesuai PDF; datapipeline yang belum menyediakan field.

## Metode & bukti

- Verifikasi 29/09: grep + baca langsung `src/regime/{config,classify,state,strategies_v2,engine}.py` di D:\bots\trenches-playbook-bot
- Test gap: `pytest tests/test_regime_v2_{early_tranches,holders,distribution,k28_smartmoney}.py` → **16 passed in 0.38s**
- Riwayat fix: B-1 diperbaiki 31/08 (TDD RED→GREEN, sesi 29/08); A-1 & C-1
  masuk bersama porting ke D: + K-series (lihat journal K)
