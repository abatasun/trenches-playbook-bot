# VONIS K214 — Adaptive SL Dinamis + Emergency Exit Distribusi (Shadow)

Dibuat: 10/12/2026 · Status: **DITOLAK di kedua repo** · Prereg: `preregister_k214_adaptive_sl_3011.md`
Data: n=33 close ber-cf per repo (prereg n≥30 terpenuhi). Periode SOL 30/11–10/12, RH 01/12–10/12.
Probe: `tools/_k214_vonis.py` (SOL) + output mentah `logs/k214_vonis_20261210.txt`.

## Hasil per kriteria prereg

| Kriteria | SOL | RH |
|---|---|---|
| (a1) TRAIN med & Σ > 0 | med +3.29 / **Σ −6.80 ✗** | med +4.24 / Σ +69.6 ✓ |
| (a1) OOS med & Σ > 0 | med +1.53 / **Σ −4.72 ✗** | med +0.72 / Σ +96.6 ✓ |
| (a2) Split 15/15 literal | TRAIN15 Σ −22.7 ✗ | **OOS15 med −0.11 ✗** |
| (b) Konsisten never-went (MFE<5%) | med +3.81, Σ +98.9 ✓ | med +3.39, Σ +193.1 ✓ |
| (c) Coverage bs ≥ 80% baris | **6% ✗** | **30% ✗** |

Flip live mensyaratkan (a) AND (b) AND (c) → **kedua repo GUGUR**.

## Robustness (kenapa bukan soal cara memotong)

- **SOL**: gugur di 10/10 titik potong (cut 12–21). Σ negatif stabil.
- **RH**: Σ OOS didominasi 1 kasus disaster-cut `0x717d38` (+94.1pp; real −99% →
  diselamatkan). Tanpa kasus itu Σ OOS ≈ +2.5. Median OOS lulus hanya di 4/10 titik potong.
- **Dedupe per token** (4 token SOL & 8 token RH muncul 2x — re-entry, state
  in-memory reset per respawn): n SOL 26, RH 20 → RH berubah jadi GUGUR
  (OOS med −0.53 / Σ +75.9). SOL tetap GUGUR.
- Trigger mix: hampir semua T1 (SOL 32/33, RH 24/33). T4/T5 nyaris tak pernah terpicu.

## Struktur temuan (muncul sama di 2 repo independen)

1. Adaptive SL **pandai memotong bencana** (never-went sehat di kedua repo).
2. Tapi T1/T5 **membantai winner**: went-up (MFE≥5%) Σ −110 (SOL) / −27 (RH).
   Contoh SOL: `7jx6` real +40% vs would −5% → cf −45pp.
3. Asimetri struktural: SL mengencang hanya bisa menyelamatkan (bounded oleh
   outcome bencana), sementara false-cut pada winner kehilangan seluruh upside.

## Keputusan

- **DITOLAK untuk flip live, kedua repo.** Nol perubahan live.
- Shadow TETAP log-only (`adaptive_exit_shadow_enabled=True`) — datanya dipakai
  riset lanjutan K246 (isolasi komponen disaster-cut), bukan untuk K214 lagi.
- Watchdog vonis dimatikan (tugas selesai).

## Tindak lanjut — K246 probe (dieksekusi 10/12, sama hari): DEAD END

`tools/_k246_probe_disaster.py`: pasangkan tiap tick trigger dgn outcome akhir,
label disaster (≤ −30%) / middle / false-cut (> 0).

- Disaster nyata nyaris tidak ada: SOL **0/36** trigger (cutloss −12% sudah
  membatasi outcome; tidak ada close ≤ −30% sama sekali), RH **1/33**
  (`0x717d38` −99%) — dan trigger-nya fire di pnl **−100%** (rug instan antar
  tick, tidak bisa diselamatkan; kontribusi cf +94pp-nya murni artefak konvensi
  fill level tetap).
- False-cut (SOL 10, RH 13) TIDAK bisa dipisah dari middle di saat trigger:
  pnl@trigger med −5.5 vs −5.5 (memang titik threshold), bars 0 & MFE 0 di
  kedua kelompok; vr/hd beda tipis, n kecil. Tidak ada fitur pemisah.
- **Vonis K246: komponen disaster-cut tidak layak jadi gate.** Jalur
  adaptive-exit DITUTUP. Shadow dibiarkan log-only sampai diputuskan off.
