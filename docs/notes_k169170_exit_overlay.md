# K169/K170 (11/11) — SHADOW EXIT OVERLAY lane D: cap lahir-merah + floor trail
# (runtut a→b dari opsi K168; log-only, NOL gate, pola K167/K139)

## Latar data (jurnal 30 HARI lane D_MIGRATED, n=53 SELL — cek ulang 11/11)

Koreksi istilah: "30h" di notes K167/K168 = **30 hari** (bukan 30 jam).

| Exit | n | med outcome | med MFE |
|---|---|---|---|
| TRAIL | 44 (83%) | −2,3% | 8,8% |
| TP | 5 | +23,3% | 41,2% |
| cut-loss | 3 | −14,1% | 0,1% |
| SL | 1 | −43,6% | 15,5% |

- Lahir-merah (MFE<2%) n=16, med −10,7%, Σ −171pp → kandidat cap −5% (K169).
- Trail ikut turun dari peak rendah → kandidat floor (K170).
- **Desain kunci**: NOMFE live K134 (nomfe_live_enabled=True) SUDAH exit posisi
  bars≥2 & MFE<10% di harga pasar. Level statis naif ("exit −5%") tidak akan
  pernah terpicu sebelum NOMFE → overlay ini COUNTERFACTUAL: mengukur fill
  hipotetis vs outcome exit nyata yang sesungguhnya terjadi.

## Implementasi

- `src/regime/shadow_exit_overlay.py` (log-only, fail-open, rollback 1 flag):
  - `observe_tick(...)` per posisi D di jalur live K85 (~90s):
    * status **redbirth** (K169): bars≥2 & MFE<2% → cap −5% dipantau (dedupe).
    * status **floor_hold** (K170): posisi PERNAH hijau (peak≥entry×1,02) dan
      live px menembus trail efektif TAPI masih di atas entry×0,97 → hold
      hipotetis, `hold_px` disimpan utk delta close. Posisi lahir-merah TIDAK
      digondol floor (jalur nyata yang exit).
  - `observe_close(...)` (2 hook: jalur K85 + main loop SELL): baris "close"
    dgn outcome nyata + flag redbirth/floor_hold + hold_px.
  - Helper `overlay_trail_pct(trail, had_green)`: max(trail, 3%) hanya utk
    posisi hijau (floor trail minimum 3%).
- Config: `shadow_overlay_d_enabled=True` (satu-satunya flag; konstanta di modul:
  TRAIL_FLOOR 3%, GREEN_GATE +2%, REDBIRTH MFE<2% & cap −5%).
- Hook engine (3 titik): K85 tick (setelah hook K167), K85 close, main-loop close
  (mfe_pct fallback dari `ev.ctx["mfe_pct"]` — pos di jalur bar sudah None saat
  hook jalan).

## Bukti

- Test baru `tests/test_k169170_exit_overlay.py` (13): flag off, lane non-D
  diabaikan, redbirth dedupe, redbirth tidak terpicu (bars<2/MFE≥2/None),
  floor_hold posisi hijau (+hold_px tersimpan), floor TIDAK aktif utk posisi
  tak-pernah-hijau (redbirth sah tetap tercatat), live≤floor nol hold, close
  pasangan + clear state, close floor_hold bawa hold_px, helper trail floor,
  boundary had_green, fail-open NaN/None/0, default config.
- Suite penuh **1205 passed, 2 skipped** (80,5s) — dari 1192 → +13.
- Wiring test K133: jendela inspeksi `_k85_watch_loop` dilonggarkan 6000→7000
  char (hook K167+K169/K170 menggeser blok TP keluar jendela lama).
- Backup: `engine.py.bak_k169170_20261111_1148`, `config.py.bak_k169170_20261111_1148`.
- Restart 11:55:25 — census psutil normal (cmd wrapper + python parent/child),
  banner OK, K85 aktif 90s, discovery 202 token dimuat, scan pertama selesai.
  Sesi bersih: nol traceback/error baru (grep seluruh log hanya kena sesi lama).

## Protokol promosi (belum tindakan)

1. Tunggu n≥30 close per status (~beberapa minggu; D ~10 SELL/hari saat aktif).
2. Analisis delta counterfactual:
   * redbirth: delta = outcome_nyata − (−5%) → negatif = cap lebih baik.
   * floor_hold: delta = outcome_nyata − ((hold_px/entry−1)×100) → negatif =
     hold lebih baik (floor seharusnya dieksekusi di hold_px).
3. Baru pertimbangkan pasang live (gate/fungsi nyata) dgn OOS split-waktu.
4. Rollback: `shadow_overlay_d_enabled=False` + restart (1 flag).
