# K173 (12/11) — Usulan promosi TR8 shadow-exit → kandidat exit lane D
# (runtut a→b→c dari sesi cek shadow 12/11; status: USAulan, BELUM dipasang — nunggu keputusan operator)

## Bukti (tools/shadow_exit_report.py + replay net-lot K104, 12/11)

Pairing 241 trigger → 207 SELL nyata (match ≤7 hari, dedupe lintas-restart),
basis `entry_usd` (fallback $1.000 pra-K104). OOS cut 24/10 07:46.

| Rule | n | Net | Menang | TRAIN | OOS | medΔ |
|---|---|---|---|---|---|---|
| TR8 | 66 | +$1.665 | 54/66 (82%) | +$1.337 | +$328 | +1,5pp |
| TR10 | 58 | +$883 | 31/58 | +$841 | +$42 | 0,0pp |
| TR12 | 32 | +$591 | 19/32 | +$554 | +$36 | 0,0pp |
| NOMFE | 43 | +$1.437 | 30/43 | +$914 | +$523 | +4,6pp |

TR8 per-regime: **D +$1.171 (29/35)** · C +$285 (15/19) · DEAD +$325 (7/8) ·
B +$39 terkoreksi (−$116 artefak pairing: trigger 08/11 21:48 dipasangkan ke
TP +10% yang terjadi 14 jam SEBELUM trigger — pairing report pakai SELL
pertama-setelah-trigger, bukan yang paling dekat; koreksi manual).

## Uji ketahanan (ala K156 flat-delta)

- Buang top-3 hemat → sisa **+$1.021** (n=63) → tanda tetap positif, bukan 1-token lucky.
- Kasus rugi cuma 8 (Σ −$301); winner >+15% yang dipotong: praktis nol
  (1 kasus selisih $0,01).
- Biaya: savings = selisih pct × entry_usd; biaya round-trip sama di dua sisi
  (satu exit), tak memengaruhi delta. Median RT riil 2,65% (n=492).

## Kenapa lane D dulu (bukan semua regime)

1. Kontributor terbesar (+$1.171, 70% net) dan paling sepi gate exit lain.
2. d_trail_pct=10 (K-P3) terbukti baik, tapi TR8 menghemat ekor yang trail-10
   biarkan menguap; risiko memotong winner lambat terukur ≈ nol di sampel ini.
3. K169/K170 overlay baru lahir (0 baris) — jangan tumpuk; TR8-D bisa jadi
   baseline pembanding overlay.

## Desain pemasangan (saat disetujui)

- 1 flag baru: `d_trail8_promoted: bool = False` → True = lane D pakai trail 8%
  (d_trail_pct tetap 10 utk regime lain; TIDAK mengubah C/B/DEAD).
- Alternatif konservatif: turunkan ambang via tier mcap K131 (trail tier per
  mcap entry) — hanya kelas mcap dgn pasangan TR8 terbanyak.
- Rollback: flag False + restart (1 flag).
- Evaluasi: n≥30 close lane D pasca-promosi, bandingkan med outcome TRAIL vs
  baseline −2,3% (K169 notes) + Σ net.

## Prasyarat sebelum flag ON

- [ ] Fix K159c entry-lane terverifikasi oleh ≥3 BUY baru (jsonl terisi).
- [ ] Backlog K158–K172 ter-commit (working tree bersih) supaya rollback
      per-flag tidak tercampur diff besar.
- [ ] NOMFE outlier-check terpisah (medΔ +4,6pp mencurigakan) — jangan promosi
      bersamaan.
