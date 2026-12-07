# PREREG K243 — SHADOW VOL/LIQ/TX point-in-time (RH instance)

Tanggal: 08/12/2026 · Status: DITULIS SEBELUM data forward terkumpul · Jenis: shadow pengukuran (log-only)

## Latar
docs/studi_gate_vol24_liq_0712.md: counterfactual gate "vol24>liq" penuh
survivorship bias (45% pasangan hilang, rata-rata -$6,1/trade). Temuan kandidat:
tx24 rentang 500-2000 = PF 1,5-2,5 (n=81, 14 token). Tidak sah utk gate — butuh
data point-in-time.

## Hipotesis yang diukur (semua via logs/regime_shadow_volliq.jsonl)
- H1 (operator): vol24 > liq = sehat → kelompok ratio>1 lebih profit
- H2: tx24 sweet-spot 500-2000 → WR/PF lebih baik
- H3: churn ekstrem tx24>=2000 → lebih buruk

## Kriteria vonis (TERKUNCI, ditulis sebelum data)
Vonis H1 DITERIMA sbg kandidat gate bila:
- n >= 50 close (join shadow x jurnal BUY-SELL FIFO)
- PF kelompok ratio>1 >= 1,2 DAN PF kelompok ratio<=1 <= 1,0
- Arah konsisten di >= 2 dari 3 regime utama (B/C/D)
Vonis H2 DITERIMA bila: WR+PF rentang 500-2000 > semua zona lain dgn n>=30,
konsisten TRAIN/OOS split 50/50 atau split 2027-01-01.
H3 dievaluasi bersama H2 (inversi ekor).

## Aturan
- TIDAK ada perubahan gate sebelum kriteria di atas terpenuhi.
- Re-analisis tiap n+30 atau mingguan (manual, tanpa cron — keputusan operator 07/12).
- Rollback shadow: shadow_volliq_enabled=False + restart (1 flag).
