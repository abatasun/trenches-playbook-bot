# Audit PDF vs Regime Engine v2 — per regime (31/08)

## Metode
PDF 23 halaman dibaca ulang bab-per-bab, dicocokkan dengan kode aktual
(strategies_v2.py, strategies_bd.py, classifier.py, config.py) — bukan
dari ingatan.

## A. EARLY DISCOVERY — 6/7 sesuai PDF

| Konsep PDF | Implementasi | Status |
|---|---|---|
| Bab 5: Proof of demand dulu (pump≥100%) | `early_pump_pct=100` | ✅ |
| Bab 7: Tunggu retracement, observasi | retrace ≥30% dari peak | ✅ |
| Bab 7: Absorption = no new lower low | `low_since` + streak 8 bar | ✅ |
| Bab 8: Entry di RECLAIM (bukan di dip) | reclaim level = low×1.10 | ✅ |
| Bab 8: Entry bertahap (E1 reclaim/E2 retest/E3 momentum) | TP1 saja lalu exit | ⚠️ SIMPLIFIED |
| Bab 8: TP bertahap | TP 40/80/150% di config, TP1 aktif | ⚠️ |
| SL -35% (backtest FROZEN) | `early_sl_pct=-35` | ✅ |

**Gap A-1 (minor):** PDF mensyaratkan 3 tranche entry; engine v2 masuk 1 tranche
penuh lalu exit di TP1. Ini disederhanakan saat porting. Trade-off: mengurangi
ekspozisi bertingkat (risiko) tapi juga mengurangi upside (PDF: E2/E3 menambah
ukuran saat konfirmasi makin kuat). KEMBALIKAN ke 3-tranche setelah engine
stabil? → keputusan user, tidak mengubah strukturnya.

## B. MOMENTUM CONTINUATION — 3/5 sesuai PDF

| Konsep PDF (bab 24 #2 + bab 3-B) | Implementasi | Status |
|---|---|---|
| Volume ↑ | vol_expanding (3 bar > avg×1.2) | ✅ |
| Liquidity ↑ | liq_rising (2 bar naik) | ✅ |
| Price reclaim/continuation | close ≥90% peak | ✅ |
| **Holders ↑** | TIDAK jadi syarat | ❌ GAP B-1 |
| **Smart wallets aktif** | TIDAK jadi syarat | ❌ GAP B-2 |

**Gap B-1/B-2 (penting):** PDF eksplisit: momentum entry butuh Holders ↑ DAN
smart wallets aktif. Field `holders`/`top10` SUDAH ADA di TokenState tapi
tidak di-fetch engine dan tidak masuk syarat classifier. Fix yang disarankan:
1. Engine fetch holders per cycle (Birdeye/GMGN — 1 call, hanya utk kandidat B)
2. Classifier B: `holders_delta_3bar > 0` jadi syarat ke-3
3. Smart wallets: GMGN sm signal (observasional) — jangan blocking gate dulu
   (pelajaran smartmoney study: data SM bisa false-positive)

## C. POST-PUMP — 5/6 sesuai PDF

| Konsep PDF | Implementasi | Status |
|---|---|---|
| Bab 3-C: "tidak murah hanya karena -45%" — butuh re-accumulation | retrace ≥ threshold + absorb | ✅ |
| Bab 7: absorption definition | 3 bar no-new-low (4h) | ✅ |
| Bab 8: entry setelah reclaim | entry saat absorb→reclaim | ✅ |
| Parameter per kelas mcap (backtest) | major 15% / micro 30% | ✅ |
| Bab 13: Type-3 death dip ditolak | vol_collapsed → DEAD | ✅ |
| Bab 13: Type-2 DISTRIBUTION terdeteksi eksplisit | hanya via vol pattern | ⚠️ PARTIAL |

**Gap C-1 (minor):** distribusi (lower-highs + repeated rejection, bab 13
Type 2) belum jadi gate eksplisit di Regime C. Saat ini dip yang gagal
(rebound >98% peak) mengembalikan machine ke PUMPED — itu menutup sebagian
kasus. Opsional: hitung lower-high count → ≥3 = tolak entry.

## D. MIGRATED — 3/3 sesuai PDF

| Konsep PDF (bab 3-D) | Implementasi | Status |
|---|---|---|
| "Bukan setiap graduation harus dibeli" | demand filter 3 bar | ✅ |
| "Yang menarik: token yang mempertahankan demand" | close ≥95% migration price | ✅ |
| Microstructure berubah → setup berbeda | regime terpisah dgn param sendiri | ✅ |

Tidak ada gap. Catatan: flag `migrated` di RH belum ada sumbernya (Gecko RH
tidak expose atribut migration seperti Pump.fun) — Regime D akan kosong
sampai flag tersedia. Bukan ketidaksesuaian strategi, tapi keterbatasan data.

## RINGKASAN
- Total 17 poin PDF dicek: 14 sesuai, 3 gap (A-1 minor, B-1/B-2 penting, C-1 minor)
- Prioritas fix: B-1 (holders ↑) — data sudah setengah tersedia, 1 call/cycle
- B-2 (smart wallets) = observasional dulu, bukan gate (lesson smartmoney study)
- C-1 & A-1 = opsional, keputusan user (A-1 mengubah perilaku entry = business decision)
