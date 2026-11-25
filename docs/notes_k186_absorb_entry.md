# K186-Note — Absorption-Entry ala Mage (ugly reaccumulation) — kajian observasional

**Tanggal**: 16/11/2026
**Sumber**: tweet @magersih 16/11 + PDF "Runner Detection" bab 4 (*ugly
reaccumulation*: pump → retrace → sideways, vol compression + repeated
absorption = informatif, bukan dead token).
**Pertanyaan operator**: gambaran entry apa yang cocok dipasangkan dgn exit mage (K183/K184)?

## 1. Uji retro (jurnal, n=344 BUY matched absorb_bars, 01/09→12/11)

| absorb_bars saat entry | n | WR | PF | Σ PnL |
|---|---|---|---|---|
| 4 bar | 138 | 31% | 0,66 | -$7.753 |
| 5-6 bar | 148 | 28% | 0,71 | -$6.900 |
| **≥7 bar** | 41 | 29% | **1,34** | **+$2.127** |

Bucket absorb≥7 konsentrat di C_POSTPUMP (35/41). Selaras tesis: absorption
panjang = seller diserap → basis entry yang sehat.

## 2. Uji ketat — BELUM LULUS

- ex-top-3: Σ -$4.184, PF 0,32 (top3 = $+6.311) → jackpot dependence.
- Split-waktu: TRAIN PF 0,09 vs OOS PF 3,48 — tanda tidak konsisten.
- Kandidat lain yg diuji sama-sama gugur (K185): low-flow vr<0,5 (ex-top3
  PF 0,32), D_MIGRATED+vr<0,5 (ex-top3 0,28 / OOS 0,21).

## 3. Vonis

- TIDAK layak gate. Observasional saja — pasang **K186 log-only**:
  `absorb_bars/retrace_pct/lower_high_count` kini ikut di row
  `regime_shadow_ind_entry.jsonl` (kolom tambahan; konsumen lama aman).
- Re-vonis saat n≥30 per bucket di era forward + tahan ex-top3.
- Gambaran entry "terbaik" sementara (belief, bukan gate): entry pasca-
  absorption panjang di C_POSTPUMP, tanpa FOMO akselerasi (vr<1 saat entry;
  bucket vr>=1 PF 0,67-0,82) — dipasangkan exit flow-flip mage (FF2/FF1).

## 4. Implementasi K186 (16/11)

- `src/regime/shadow_ind_entry.py`: `observe_buy()` menerima
  `absorb_bars/retrace_pct/lower_high_count` → 3 kolom baru di row.
- `src/regime/engine.py` (K139 call-site): strategi objek (`strategies[token]`)
  → `self.absorb / self.peak / self.lower_high_count` dikirim saat BUY.
- NOL efek keputusan (log-only). Rollback: shadow_ind_entry_enabled=False.
- Test: 7 passed (ind_entry suite) + smoke kolom baru.

## 5. Related

- K183 `tools/ind_exit_oos.py`, K184/K185a flow-snapshot exit (m5+h1)
- K185 gate entry flow GUGUR: docs/notes_k185_mage_entry_flow.md
- K185b GT flow cache: tools/gt_flow_recent.py + cron 30m
- docs/notes_mage_runner_detection.md (pemetaan konsep → gap bot)
