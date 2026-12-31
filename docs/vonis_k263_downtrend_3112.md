# VONIS K263 — Downtrend Shadow (gate entry ss=0)

Dibuat: 31/12/2026 · Prereg: docs/prereg_k263_downtrend_3112.md (terkunci commit 31/12) · Data: pairing 324 trade (16/11–31/12)

## Hasil (net cost 0,9% all-in)

| Segmen | ss=0 | ss=1 | selisih median |
|---|---|---|---|
| DESAIN (<01/12) | n=21, med -2,09%, Σ -66,3$, WR 10% | n=3, med -0,37%, Σ -0,4$ | +1,72pp |
| BLIND (≥01/12) | n=225, med -1,00%, Σ -388,4$, WR 24% | n=75, med -0,67%, Σ -6,1$ | +0,33pp |

- H1 kelas ss≥2 KOSONG (skor tak pernah ≥2 pada BUY nyata) → kelas pembanding prereg tak terisi
- H2: s_retrace=0 (n=216, med -0,98%, Σ -209$) vs =1 (n=30, med -7,18%, Σ -246$) → arah TERBALIK dari harapan (retrace dlm justru lebih buruk)
- H3: s_demand=0 (n=232, med -1,00%) vs =1 (n=14, med -10,99%) → arah terbalik juga

## Kriteria prereg (2-dari-3): GAGAL

1. Median ss=1 > ss=0 di dua segmen ✓ (+1,72pp / +0,33pp) — tapi ambang efektif prereg ≥3pp → ✗
2. Σ kelas-blok (ss=0) = -455$ memang buruk, TAPI 56/246 trade kelas-blok adalah WINNER Σ +$264$ (WR 23%) — memblok ss=0 = membuang 106/246 raw-winner ✗ (gate kejam)
3. WR ss=1 35% vs ss=0 23% = −12pp ✓ (lolos)

1 dari 3 → **GUGUR** (prereg: butuh 2-dari-3).

## Simulasi gate ss=0 (jika dipaksakan)

- Blok 246 trade Σ -455$ TAPI korban 56 winner +$264 → net hemat hanya ~$190/bulan dgn membunuh 23% WR kelas blok
- Winner terbesar yang keblok: 5× TP_LIVE +20% (C_POSTPUMP/D_MIGRATED) — gate ini MEMBUNUH justru TP kelas berat

## Vonis: **GUGUR — jangan jadi gate. Shadow k114/downtrend retire penuh.**

- Kriteria prereg tidak terpenuhi; s_struct tidak informatif sebagai gate biner
- s_struct≥2 tak pernah terjadi pada BUY nyata = skoring tak pernah menjangkau kelas pembanding
- Rollback n/a — tidak ada yang dipasang. Flag retire config sudah off (commit retire).

## Jejak
- Eval: hermes-scripts/eval_k263_downtrend.py (+ probe dt_*.py di Temp)
- Anti-fixture-leak: 24.991→563 token hex-valid; 14 symbol placeholder dibuang
