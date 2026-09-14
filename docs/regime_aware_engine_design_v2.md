# Regime-Aware Engine — DESAIN v2 (rewritten from principles, 31/08)

## Kegagalan v1 (diakui)
- StrategyState frankenstein: 4 regime dipaksa ke satu dataclass dengan field
  campur (trail_pct / tp_px / migrated_price / baseline) → logika entry kacau
  saat regime transition.
- Classifier & strategy saling membutuhkan data yang masing-masing tidak punya
  → data flow kotor, duplikasi logika absorb/baseline dari kode lama.
- Test menangkapnya: Regime C MAJOR tidak entry padahal syarat terpenuhi.

## PRINSIP v2 (dari PDF, bukan dari kode lama)

PDF bab 23: SATU pipeline per token:
  DISCOVERY → FILTER → WALLET → MARKET STRUCTURE → ABSORPTION → RECLAIM
  → ENTRY → EXIT → JOURNAL

PDF bab 3: token punya REGIME (A/B/C/D) yang BERUBAH seiring waktu.
Regime menentukan: (a) kapan boleh entry, (b) exit style, (c) sizing.

### Prinsip 1 — TokenState tunggal, faktual (bukan campur)
Setiap token punya SATU TokenState berisi data FAKTA (bukan logika):
  bars 4h, umur, mcap, liq, vol history, migrated flag, holders delta.
Tidak ada baseline/peak/absorb_streak di sini — itu STATE STRATEGI.

### Prinsip 2 — Strategy = objek kecil per regime, satu interface
Setiap regime punya strategy class sendiri dengan interface sama:
  class RegimeStrategy:
      def on_bar(bar, token_state) -> Event | None
      def on_regime_change(new_regime, token_state)  # handover bersih
Strategy BARU dibuat saat regime berubah (state fresh), MAKSIMAL
membawa data warisan yang relevan (peak, entry) — dihantarkan eksplisit
via on_regime_change, bukan dibagi satu object besar.

### Prinsip 3 — Regime menentukan STRATEGY + PARAMS, bukan logika if/else
di dalam satu fungsi raksasa. Tidak ada lagi "if regime == B ... elif C..."

### Prinsip 4 — Event jurnal seragam
Semua event: {ts, token, regime, strategy, kind, price, usd, msg}.
Evaluasi per regime = group by regime.

## STRUKTUR v2

```
src/regime/
  state.py        # TokenState (faktual) + persistence
  classifier.py   # classify(TokenState) -> regime (pure, dari data faktual)
  strategies/
    base.py       # RegimeStrategy ABC: on_bar, on_regime_change, events
    early.py      # Regime A (port dari trenches machine, param FROZEN)
    momentum.py   # Regime B (baru, PDF bab 24 #2)
    postpump.py   # Regime C (param per mcap; port dari major_dip, param dari backtest)
    migrated.py   # Regime D (baru, PDF bab 3-D)
  engine.py       # loop: fetch → classify → strategy.on_bar → journal
  journal.py      # CSV seragam + evaluasi per regime
```

## KEPUTUSAN KUNCI v2
1. TIDAK reuse StrategyState v1 — buang, mulai dari data model baru.
2. Port logika trenches/major_dip PER STRATEGY CLASS dengan test masing-masing
   (bukan fungsi raksasa).
3. Classifier murni fungsi dari TokenState (faktual) — tanpa state strategy.
4. Regime change = event eksplisit: strategy lama di-close/handover, strategy
   baru dibuat fresh. Tidak ada campur state.
5. Paper capital per token $1.000 (tetap), kill criteria per regime.

## URUTAN
v2.0: skeleton + state + classifier (test dulu)
v2.1: strategies A & C (port logika teruji)
v2.2: strategies B & D (baru)
v2.3: engine + journal + window
v2.4: migrasi (Major Dip masuk, trenches paralel 2 minggu)
