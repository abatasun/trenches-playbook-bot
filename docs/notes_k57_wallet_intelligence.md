# K57 — Wallet Intelligence: Ranking + Deep-Dive + L1 Log-Watcher Design

**Tanggal**: 09/09/2026
**Pertanyaan user**: "bisa track wallet paling aktif & profitable, winrate & PF tinggi
dengan data & tools yang ada?" + "bisakah dibuat bot following mandiri?" +
"ada teknologi eksekusi secepat wallet yang di-mirror?"

---

## 1. Ranking wallet (SELESAI — pipeline jalan)

**Metode**: GMGN SM+KOL feed → 81 wallet kandidat → `portfolio.profits` batch
(1 call, maks 100 wallet) → realized profit & ROI 7 hari.

**Top 10 (profit >$10K + ROI ≥20% + trades wajar 50-2500):**

| # | Wallet | Twitter | Profit 7d | ROI 7d | Trades |
|---|---|---|---|---|---|
| 1 | 0xbf004bff…ed4903 | @aa_AFeng | +$35.707 | **+88%** | 323 |
| 2 | 0xf07ebe1b…b0792973 | anon | +$44.844 | +64% | 1.114 |
| 3 | 0x1cddd45b…f9d9 | anon | +$44.789 | +58% | 1.172 |
| 4 | 0x8feeda73…7e29df | anon | +$49.268 | +55% | 1.143 |
| 5 | 0x98469ccf…f59bc212 | anon | +$54.514 | +42% | 355 |
| 6 | 0x9631335762…d52745 | @Saint_pablo123 | +$140.961 | +29% | 1.321 |
| 7 | 0x7a2363a4…5078d2e6 | @HunterOnlyETH | +$111.933 | +26% | 2.021 |
| 8-10 | (lihat wallet_ranking.json) | | | | |

Data penuh: `C:/Users/akunp/AppData/Local/Temp/wallet_ranking.json` (81 wallet,
termasuk bottom -$97K/7d sebagai kontras).

## 2. Deep-dive parsial — TEMUAN PENTING

Verifikasi activity feed 3 wallet top:
- @aa_AFeng (ROI +88%): last-19 sell **100% win** ✅ konsisten
- 0x98469ccf (ROI +42%): last-8 sell **0% win** ❌ berbalik
- Saint_pablo123 (+$140K): last-10 sell **30% WR** ❌ profit sudah dipanen

**Kesimpulan**: PnL 7d ≠ kelayakan copy. Perlu WR/PF per-tx sebagai filter kedua.
2 dari 3 "top PnL" sedang memberikan uang balik ke pasar.

**Batas jujur**: sample 20-30 tx terakhir per wallet; PF per wallet butuh
100+ tx + periode konsisten. Endpoint activity: `portfolio.activity`
(--wallet addr, --limit 100) — jalan utk wallet biasa, KOSONG utk wallet
fomo-internal (unipcs: 0 hits — eksekusi internal fomo, wallet tak diekspos).

## 3. Bot following mandiri — verdict

**Teknis feasible** (activity polling 0.6s, fields lengkap) — **TAPI full-copy
DITOLAK data**:
1. Timing edge tak ikut tersalin: polling telat 5-15 menit; 71% MFE ≤2 bar
2. Ukuran asimetri: mereka keluar bertahap $50K+, kita $1.000 di urutan belakang
3. Copy mentah terbukti PF 0.53 (K53, 28 trade)
4. Wallet top berubah perilaku (Saint_pablo kasus)

**Pola yang disetujui**: FOLLOW = SINYAL, bukan eksekusi (hibrida):
```
wallet konsisten → feed K28-ext → watchlist → gate penuh kita
→ entry via regime engine (exit PF 1.28) → journal per-sumber utk evaluasi
```
Bukan bot mandiri baru (aturan user: integrasi ke bot existing).

## 4. L1 Log-Watcher — TES TEKNIS JALAN (feasible)

| Level | Teknologi | Status |
|---|---|---|
| L1 log-watcher | `eth_getLogs` polling 150-500ms per wallet mirror | ✅ TES OK (RPC RH: eth_getLogs hidup, dapat log nyata) |
| WebSocket `eth_subscribe` | — | ❌ 404/400, TIDAK tersedia di RPC publik RH |
| L2 private orderflow | relasi sequencer | ❌ tak tersedia publik |

Bukti Loxley juga polling 150ms HTTP (bukan ws) — konsisten.
Gap vs whale dengan L1: **1-3 detik** (vs 5-15 menit sekarang).

**Gap yang tak tertutup teknologi**: premium harga (71% MFE ≤2 bar), ukuran
asimetri ($1.000 filler), wallet berbalik (filter WR/PF wajib).

## 5. Urutan implementasi (kesepakatan)

1. **Senin 14/09**: finalisasi deep-dive WR/PF (10 wallet × 100 tx) →
   shortlist konsisten; diputuskan bersama agenda lain (K53 [SM], PRM, K56)
2. **Minggu depan**: K28-ext feed wallet konsisten → paper, PF per-sumber diukur
3. **Eval berikutnya (±2 minggu)**: kalau "wallet-konsisten + gate" > non-SM
   (PF 0.98) → build **L1 log-watcher observasi** (rekam latency + harga,
   TANPA eksekusi) → ukur edge yang selamat setelah gap waktu
4. **Terakhir**: eksekusi nyata via pons router — hanya kalau observasi
   menunjukkan edge positif konsisten; paper-only rule tetap berlaku

## 6. Related

- K53 [SM] PF 0.53: docs/notes_k53_maran_fomo_exit_liq.md
- K52 DS: docs/notes_k52_distribution_score.md
- K38/K40 whale & archetypes: references/k37-k38-fomo-whale-case.md
- Loxley referensi open-source: github.com/shmidtqq65/loxley
