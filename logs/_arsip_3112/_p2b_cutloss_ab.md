# P2b — A/B CUT-LOSS DINI 12% (K50) · replay path-sama + OOS split-waktu

Tanggal: 2026-10-09 18:35 · alat: `tools/trail_ab_replay.py` (mode `--rule cutloss`) · READ-ONLY
Freeze data: `logs/_replay_freeze_20261009_1826.json` (144 pasangan; Sep n=114 · Okt n=30)

## Metode
- Path bar **sama** untuk kedua aturan (bar 4h dari `logs/regime_state/*.json`), window `[BUY.ts, SELL.ts+4h]`.
- Envelope seragam: trailing 15% (exit-only, `bar.close < peak*0.85`), SL −20%, TP cap +40%.
- Urutan evaluasi per bar = `ExitOnlyStrategy.on_bar`: update MFE → **cut-loss dini** → trailing → SL → TP → timeout.
- Cut dini = `umur>=2 bar` **dan** `MFE<10%` **dan** `low <= entry*(1−cut)`.
- `--fill level` = zero-latency (isi tepat di level) · `--fill close` = latensi 1 bar (isi di close bar evaluasi, = cara live mengisi).
- Split-waktu OOS: Sep (≤30/09) vs Okt (01–09/10).

## Hasil

### A) 12% vs OFF (apakah gate ini berguna?) — fill=level
| Window | cut 12% | OFF | Δ(cut−OFF) | p |
|---|---|---|---|---|
| Sep | −$9.874,1 | −$11.167,4 | **+$1.293,3** | 0.019 |
| Okt | −$1.006,4 | −$1.517,3 | **+$511,0** | 0.109 |
| ALL | −$10.880,5 | −$12.684,7 | **+$1.804,2** | 0.004 |
| tag=cut (n=20) | −$2.534,0 | −$3.518,2 | **+$984,2** | 0.046 |

→ zero-latency: cut 12% **lebih baik** dari OFF, konsisten dua window. **Jangan disable** (konfirmasi [D3 09/10] di `config.py`).

### B) 12% vs OFF — fill=close (latensi realistis)
| Window | cut 12% | OFF | Δ | p |
|---|---|---|---|---|
| Sep | −$10.960,8 | −$11.167,4 | +$206,6 | 0.688 |
| Okt | −$1.455,1 | −$1.517,3 | +$62,2 | 0.250 |
| ALL | −$12.415,9 | −$12.684,7 | **+$268,8** | 0.344 |
| tag=cut (n=20) | −$3.392,0 | −$3.518,2 | +$126,2 | 0.500 |

→ begitu di-isi cara live, keunggulan gate **tenggelam jadi noise** (138 dari 144 pasangan seri). Sesuai D3: yang bocor bukan gate-nya.

### C) Biaya latensi (aturan sama, hanya cara isi berbeda)
cut 12%: level **−$10.880,5** vs close **−$12.415,9** → **−$1.535,4 (−14%)**.
→ latensi 1 bar memakan **lebih besar** dari seluruh keunggulan gate vs OFF (+$1.804 pada fill ideal). **Serang latensi, bukan level.**

### D) Tangga kedalaman (semua fill=level, OOS)
| A vs B | Sep Δ | Okt Δ | ALL Δ | p(ALL) | pemenang |
|---|---|---|---|---|---|
| 12 vs 8 | 8% +$144,5 | 8% +$240,0 | 8% +$384,5 | 0.000 | 8% |
| 8 vs 6 | 6% +$292,2 | 6% +$120,0 | 6% +$412,2 | 0.000 | 6% |
| 6 vs 4 | 4% +$303,0 | 4% +$120,0 | 4% +$423,0 | 0.000 | 4% |
| 12 vs 16 | 12% +$285,0 | 12% +$147,0 | 12% +$432,0 | 0.004 | 12% |

Monoton: makin dangkal makin "menang". **Tapi ini artefak, bukan edge** — lihat §E. **Tidak ada perubahan config dari tangga ini.**

### E) Kenapa tangga itu artefak (diagnostik)
- **73% pasangan hanya punya ≤2 bar** (105/144; median 2, maks 38) → aturan berumur-minimum-2-bar dievaluasi persis di ujung resolusi data.
- Yang tersentuh cut **selalu pecundang**: pada 12% → n_fire=32, **pemenang terpotong = 0**; pada 8% → 1; 6% → 1; 4% → 2.
  Jadi "dangkal menang" = memotong pecundang lebih awal **di dalam sample yang mayoritas pecundang** (Σ aktual pasangan replay = −$2.802), bukan karena ada pemenang yang diselamatkan.
- Sample = 144 dari ~449 close (32%) → seleksi sampel kuat; arah saja yang boleh dipakai.

## Keputusan
1. **K50 cut-loss dini 12%: TETAP.** Jangan disable (A: menang OOS pada fill ideal) · jangan ubah level (D: tidak actionable) · jangan percaya "gate itu bocor" (B: netral saat fill realistis).
2. **Target berikutnya = latensi evaluasi** (−$1.535 / 144 pasangan untuk politur yang sama). Alat ukur forward: `shadow_latency_probe.py`. Alternatif A/B bermakna: **interval evaluasi 4h vs 1h** — butuh `bars_1h` di state (perubahan engine, perlu izin).

## Reproduksibilitas
State dir hidup (engine menulis ulang `bars_4h` tiap siklus) → Σ replay **bergerak antar-run** (mis. P2 Sep Σa 15%: +$6.786,5 @18:05 → +$15.077,5 @18:28; kode identik, data berubah). Karena itu run A/B wajib lewat `--freeze` / `--in`: satu titik beku = satu kebenaran.
