# K185-Note — Kandidat Gate Entry Flow ala Mage (ind_entry_oos)

**Tanggal**: 16/11/2026
**Sumber**: tweet @magersih 16/11 poin 2 — "volume leading, price lagging;
akselerasi turun <0,5x = flow menyusit" (sisi cermin K183/K184 yang exit).
**Tool**: `tools/ind_entry_oos.py` (read-only, counterfactual jurnal, nol gate).
**Pertanyaan**: kalau BUY historis dengan flow lemah DIBLOK, hasil lebih baik?

---

## 1. Data & metode

- Jurnal `logs/regime_journal.csv`: 587 pasangan BUY→SELL (08/11→16/11 periode
  jurnal 2026-08→2026-11). Fitur flow = `vol_ratio` di baris BUY (bar 4h sudah
  close saat keputusan → tanpa look-ahead). Terisi 303/587 BUY.
- usd = sidecar koreksi otoritatif (`journal_sidecar.usd_real`).
- OOS split-waktu di median-ts pasangan (13/09 09:04) — pola K183.

## 2. Kandidat aturan

| Kode | Aturan | Mirror |
|---|---|---|
| EF1 | vol_ratio < 0.5 saat entry | FF2 (exit) |
| EF2 | vol_ratio < 0.8 | — |
| EF3 | EF1 DAN jam 15-16 UTC (jam eksekusi jelek, poin 1 tweet) | FF |

## 3. Hasil (16/11)

Keseluruhan (BLOCK = yang akan diblok aturan):

| Aturan | BLOCK | KEEP |
|---|---|---|
| EF1 | n=77 WR 27% PF 1.27 **+$2.039** (avg +26,5) | n=510 WR 33% PF 0.83 **-$11.249** |
| EF2 | n=136 WR 32% PF 1.09 +$1.241 | n=451 WR 32% PF 0.83 -$10.451 |
| EF3 | n=5 WR 40% PF 1.39 +$162 | n=582 WR 32% PF 0.87 -$9.372 |

OOS split-waktu (EF1): TRAIN n=29 PF 2.78 +$4.993 → OOS n=48 PF 0.36 **-$2.954**.
Tanda BLOCK "profitable" TIDAK konsisten antar periode.

## 4. Temuan kunci — arah KEBALIKAN hipotesis

BUY dengan vol_ratio rendah justru **rata-rata profit** (+$2.039), sedangkan
population utama (flow sehat) yang menjual total -$11.249. Ini selaras pola
 Mage bab "ugly reaccumulation" + K45: pump → retrace → vol menyusut =
ABSORPTION, bukan token mati. Flow rendah saat entry ≠ sinyal buruk; justru
kandidat low-flow punya PF > 1 ketika pasar normal.

TAPI: OOS menunjukkan keunggulan ini tidak stabil (PF 2.78 → 0.36). Anti-jackpot
check (doctrine): Σ +$2.039 digendong top-3 winner +$7.061 → **ex-top-3 n=74
Σ -$5.022 PF 0.32** — persis caveat backtest Mage: profit didorong sedikit
extreme winners. Pola "low-flow profit" = jackpot dependence, bukan edge.

## 5. Vonis

- **TIDAK layak** jadi gate "larang entry flow lemah" (EF1/EF2/EF3) — data
  menolak arah hipotesis, tanda tidak konsisten OOS, DAN ex-top-3 negatif
  (PF 0.32) = jackpot dependence.
- Kandidat kebalikan (justru prioritaskan low-flow) GUGUR di anti-jackpot —
  tidak dilanjutkan tanpa bukti baru yang tahan ex-top-3.
- Flow Mage di entry-side lebih tepat jadi **fitur scoring/observasi**, bukan
  gate biner — sejalan K184 (log-only dulu).

## 6. Related

- K183 `tools/ind_exit_oos.py` (exit flow-flip, n=3, menjanjikan belum sah)
- K184 `src/regime/shadow_ind_exit.py` flow-snapshot log-only (live)
- `tools/gate_ablation.py` K90/K91/K92 (mcap/vol-D/night) — gate entry existing
- docs/notes_mage_runner_detection.md — pemetaan konsep Mage
