# PREREGISTER K251 — Gate B Mid-Cap RH (mcap ≥ $10jt diblok dari entry B_MOMENTUM)

Dibuat: 10/12/2026 17:xx WIB · Status: **TERPASANG (gate aktif)** · Trigger: keputusan operator "ya buatkan" (10/12)
Rekan: mirror K239 SOL (`b_mayor_entry_disabled`, threshold $50jt — di sana band ≥$50jt yang bobor; RH beda band, beda threshold).
Probe bukti: `trenches-solana/tools/_k250_probe_b_mikro.py` (dijalankan utk kedua repo).

## Latar
Rekap 10/12: PF B_MOMENTUM bocor di kedua repo. Bedah band mcap (jurnal close sejak 28/11, koreksi usd sidecar, split waktu 50/50):

| Repo | Band | TRAIN | OOS |
|---|---|---|---|
| RH | 1-10jt | n=20 PF 2.25 Σ+61 | n=18 PF 0.86 Σ−13 |
| RH | **10-50jt** | **n=27 PF 0.70 Σ−41** | **n=24 PF 0.27 Σ−287** |
| SOL | 1-10jt | n=1 +47 | n=3 PF inf Σ+68 |
| SOL | ≥50jt (pra-K242) | n=19 PF 0.84 Σ−46 | n=14 PF 0.01 Σ−440 |

- SOL ≥$50jt sudah diblok K242 (entry berhenti 05/12; Σ −486 = ekor close posisi pra-gate) → SOL TIDAK diubah.
- RH 10-50jt: 5 token sama di-re-entry berulang (0xd0601ce ~16x, 0xb0007d ~12x) dan **kelima negative per-token** — robust thd dedupe & bukan cluster 1-2 hari.
- Fitur vol_ratio/holders_delta TERBALIK TRAIN vs OOS di kedua repo → tidak layak jadi gate. Band mcap satu-satunya pembeda stabil.

## Aturan (dikunci sebelum data forward)
- BUY B_MOMENTUM dgn mcap ≥ $10jt → NOTE "SKIP entry: B mid-cap …" (fail-open bila mcap None — K132/K23 yang memutuskan).
- Posisi lama tetap exit-only. Band <1jt & 1-10jt tetap hidup.
- Implementasi: `engine._apply_b_mayor_gate` (RH) dipanggil setelah `_apply_b_quality_gate`; flag `b_mayor_entry_disabled=True`, `b_mayor_mcap_max_usd=10_000_000`.
- Test: `tests/test_regime_v2_k251_b_midcap_gate.py` (7 kasus). Suite penuh 1457 passed.

## Vonis / evaluasi forward
- Checkpoint 7 hari (rekap mingguan + probe): entry band 10-50jt harus NOL; B mikro (1-10jt) tidak boleh ikut memburuk (PF mikro OOS saat ini 0.86 — dianggap netral).
- Kalau mikro ikut bobor 2 checkpoint berurutan → gate diperluas ke B total (b_mom_entry_disabled), dibahas terpisah.
- Rollback: `b_mayor_entry_disabled=False` + restart (1 flag, pola K128/K239).
