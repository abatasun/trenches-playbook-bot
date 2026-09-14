# Regime-Aware Engine — Desain Restrukturisasi Fleet (31/08)

## Latar belakang
Audit menemukan fleet dibangun reaktif (bot per pertanyaan) bukan sesuai
arsitektur PDF. PDF bab 3 membagi market ke 4 REGIME — itu klasifikasi
per token, bukan 4 bot terpisah. PDF bab 23 = SATU pipeline utuh.
Regime B (Momentum Continuation, prioritas #2 mage) tidak ter-cover;
regime D (Post-Migration) terputus di gate umur 72 jam.

## PRINSIP DESAIN
1. SATU engine, SATU universe, SATU journal.
2. Setiap token DIKLASIFIKASI ke regime A/B/C/D; classifier dijalankan
   ulang tiap cycle (regime token BISA BERUBAH seiring waktu).
3. Parameter strategi = fungsi dari regime (bukan fungsi dari "bot mana
   yang menemukannya").
4. Bot lama (trenches, Major Dip) menjadi KONFIGURASI dalam engine ini —
   bukan sistem terpisah. LP Yield tetap terpisah (yield ≠ directional).

## KLASIFIER REGIME (input: umur, mcap, struktur 4h, migrasi)

| Regime | Syarat (urut evaluasi) | Strategi aktif |
|---|---|---|
| A. EARLY | umur < 72 jam AND mcap < $5M | trenches param (pump100/ret30/TP40-80-150/SL35) |
| B. MOMENTUM | volume↑ 3 bar + holders↑ + liq↑ + close > peak*0.9 (demand hidup, belum dip) | momentum: entry di continuation, trailing stop, TP terbuka |
| C. POST-PUMP | retrace >= threshold_regime dari peak (30% MICRO / 15% MAJOR) | reclaim param per kelas (trenches utk muda, Major Dip utk besar) |
| D. MIGRATED | pool berpindah bonding curve → AMM (flag migrated) + demand bertahan | continuation dgn gate likuiditas lebih dalam |

Urutan evaluasi: D → C → B → A (regime paling spesifik dulu).
Token bisa BERUBAH regime: EARLY → MOMENTUM → POST-PUMP → MATI
atau EARLY → MIGRATED → MOMENTUM.

## PARAMETER PER REGIME (dari backtest + PDF)

### Regime A (EARLY) — trenches param FROZEN (tidak berubah)
pump >=100%, retrace >=30%, absorb 8 bar, TP +40/80/150%, SL -35%, umur <72j.

### Regime B (MOMENTUM) — BARU (prioritas #2 mage)
Entry: close > peak*0.90 AND volume_3bar > volume_avg*1.2 AND liq naik 2 bar.
Exit: trailing stop 15% dari peak-after-entry (PDF bab 24: momentum scalp
dengan exit terbuka — bukan TP fixed). SL hard -15%. Max hold 14 hari.
No retrace requirement — ini regime demand masih hidup.

### Regime C (POST-PUMP) — param dari backtest 31/08
MICRO/MID (mcap <$50M): pump 100/ret 30/TP40/SL35 (trenches param).
MAJOR (mcap >$50M): pump 30/ret 15/absorb 3 bar 4h/TP15/SL15 (Major Dip).
TP30/SL20 sebagai A/B benchmark (backtest +201%/+89% — menunggu live compare).

### Regime D (MIGRATED) — BARU
Trigger: flag migrated_token (bonding curve → AMM/PumpSwap analog di RH:
launchpad pons_v2 → AMM pool).
Entry: demand bertahan 3 bar post-migration (close > migration price*0.95,
vol tidak collapse).
Exit: trailing 20% / SL -20% / max hold 14 hari.

## ARSITEKTUR KODE

```
src/regime/
  classifier.py    # classify(token_state) -> regime A/B/C/D
  strategies.py    # strategy_per_regime: {A: trench_params, B: momentum, C: dip_params, D: migration}
  engine.py        # satu loop: discovery -> per token: classifier -> strategy -> events
  journal.py       # SATU journal: setiap row membawa regime + token + event
```

- trenches machine + major_dip machine TETAP ADA sebagai strategy modules
  (reuse logic teruji); yang berubah adalah SIAPA memanggil mereka.
- Migration path: Major Dip runner di-deprecate setelah engine jalan;
  trenches runner tetap jalan sampai engine terbukti (2 minggu paralel),
  lalu diganti.

## JOURNAL BARU
logs/regime_journal.csv: ts, token, symbol, regime, event, price, usd,
equity, msg. Evaluasi per regime: expectancy/wr per regime = data utk
keputusan "regime mana yang layak hidup".

## MIGRASI BOT LAMA
| Bot | Nasib |
|---|---|
| Trenches SOL+RH | Jalan paralel 2 minggu → deprecate jika engine sehat |
| Major Dip | Langsung masuk engine sebagai Regime C-MAJOR config |
| LP Yield | Tetap terpisah (yield strategy, bukan regime) |
| WIF watch | Masuk engine sebagai token manual Regime C |
| Monitor alpha / exposure / watchdog | Tidak berubah |

## URUTAN EKSEKUSI
Fase 1: classifier + engine + konvergensi Major Dip → paper $1.000 (1 minggu)
Fase 2: tambah Regime B + D strategy (setelah Fase 1 stabil 3+ hari)
Fase 3: satu journal utk semua, evaluasi per regime (retro berikutnya)
Fase 4 (opsional): trenches konvergen penuh — butuh bukti engine sehat.

## CRITERIA SUCCESS ENGINE
- Classifier benar (spot-check manual 10 token)
- Tidak ada regime bolong (A/B/C/D semua punya strategy aktif)
- Journal satu sumber (tidak ada duplikasi event antar bot)
- 75+ test lama tetap PASS + test baru regime
