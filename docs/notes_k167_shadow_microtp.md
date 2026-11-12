# K167 (11/11) — SHADOW MICRO-TP: deteksi momen kecil di jalur live

Permintaan operator: bot harus mengambil momen market sekecil apa pun, konsisten,
profit kecil pun diambil, **+1%/hari dari total modal wallet sudah bagus** —
namun tetap terukur (evidence dulu, bukan ubah parameter asal).

## Latar data (studi 11/11, jurnal 27.866 baris, 30 hari terakhir)

- **246/427 trade (58%) sempat MFE >= +2% lalu close NEGATIF** (>=+3%: 233/413;
  >=+5%: 199/375) — momen kecil sangat sering muncul lalu hilang.
- Small-win 0..+5%: n=38, 28 di antaranya sempat MFE >= +8% — bot menahan demi
  TP +40%/trail, momen kecil lolos.
- Exit dominan jalur bar 4h: n=469, median **-11%** — terlambat utk pergerakan
  meme cepat.
- Biaya RT median per lane (dari ec+xc): B 0,83% | D 1,75% | C 3,20% |
  DEAD 4,38% → micro-TP @+2% hanya masuk akal neto di B (+1,2%); D tipis
  (+0,25%); C minus — ladder per-lane wajib nunggu data per-lane.
- Upper bound HINDSIGHT microTP@+2% (30h): +573pp ≈ +19pp/hari/lot $1.000 —
  batas atas, capture realistis 30-50% ≈ +0,6..0,9%/hari (sekitar target 1%).
- Kebocoran terbesar 30h: D_MIGRATED **-2.181pp net** dari total -2.407pp —
  micro-TP menambal peluang; kebocoran D = kandidat K-next terpisah.

## Implementasi (pola shadow K139/K137 — LOG-ONLY, NOL gate)

- `src/regime/shadow_microtp.py`: `observe_tick(cfg, token16, symbol, regime,
  live_px, entry_px)` — 1 baris jsonl saat live_px >= entry_px*(1+threshold)
  (dedupe per posisi, state in-memory `_SEEN`); `observe_close(...)` — baris
  kedua `"close"` pasangan outcome final saat posisi SELL.
- Hook 1 (engine K85 `_k85_watch_loop`, setelah `live_px` didapat, ~90s):
  observe_tick semua open position.
- Hook 2 (main loop SELL path, `_K85_OPEN.pop(token[:16])`): observe_close.
- Hook 3 (thread K85 exit path, `ev_src="k85_live"`): observe_close (SL/trail
  live).
- Config: `shadow_microtp_enabled=True`, `shadow_microtp_threshold_pct=2.0`.
- Output: `logs/regime_shadow_microtp.jsonl` (baris hit + baris close dgn
  outcome_pct/usd/mfe_pct).
- Fail-open semua; TIDAK masuk pipeline Pending/arm/recheck (pelajaran unicrit
  15/10: shadow tidak boleh pakai jalur alert live); nol efek keputusan.

## Bukti

- Test baru `tests/test_k167_shadow_microtp.py` (7): flag off nol tulis, di
  bawah level nol tulis, hit tulis 1x + dedupe, close pasangan + clear state,
  close tanpa hit nol baris, fail-open NaN/entry0/None, threshold dari cfg.
- Suite penuh **1188 passed, 2 skipped** (79,7s) — hijau (dari 1181 → +7).
- Backup: `engine.py.bak_k167_20261111_0309`, `config.py.bak_k167_20261111_0309`.
- Restart 03:12:59 (census psutil: 1 cmd wrapper + python parent-child, normal);
  banner startup normal, K85 aktif 90s, K94/discovery restore normal.
- Verify runtime: flag True, threshold 2.0, PATH jsonl benar, smoke fail-open OK.

## Selanjutnya

1. Tunggu n>=30 hit per lane (~1-2 minggu; 4,5 SELL/hari, 58% kena mikro) →
   A/B counterfactual protokol skill (paired hit→close, sign discipline).
2. Keputusan promosi: ladder micro-TP **jual 25% lot di +2%** (sisanya jalur
   normal TP/trail/SL) — PER LANE, mulai B (biaya 0,83% → net +1,2%); D/C
   butuh biaya RT per-lane sendiri (K85 jalur punya xc estimate — cek coverage).
3. K-next (terpisah): kebocoran D_MIGRATED -2.181pp net 30h (kandidat: trail
   lebih ketat / cooldown — wajib OOS split-waktu dulu).
4. Rollback: `shadow_microtp_enabled=False` + restart (1 flag).
