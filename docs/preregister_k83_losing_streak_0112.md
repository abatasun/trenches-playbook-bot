# K83 PRE-REGISTER — Losing-Streak Guard (lane regime saja, playbook dikecualikan)

**Tanggal:** 01/12/2026
**Sumber ide:** @kovainvest CAN SLIM article (`docs/kova_article_can_slim.txt`,
mapping `docs/kova_article_mapping.md` §K83 KANDIDAT)
**Status:** PREREGISTER — belum implement. Vonis = dari data, ditulis SEBELUM uji.

## 1. Rumus yang diuji

Dari urutan outcome per exit (kronologis, per lane):
- streak = jumlah exit beruntun dgn outcome ≤ 0
- **G1: streak ≥ 3** → size trade BERIKUTNYA 50% dari normal
- **G2: streak ≥ 5** → skip semua entry baru selama 24 jam (cooldown),
  posisi open tetap dikelola exit-nya
- reset: win (outcome > 0) mengembalikan size normal
- playbook paper Solana **DIKECUALIKAN** (worst streak historis = 1; guard
  tidak akan pernah terpicu → kompleksitas tanpa manfaat)

## 2. Hipotesis

Guard menurunkan drawdown kumulatif pada periode streak panjang TANPA
menghilangkan profit saat market normal. Efek samping yang diuji: guard bisa
membuat bot melewatkan entry bagus tepat setelah streak berakhir (cost of
missed recovery).

## 3. Metode uji (replay atas jurnal historis, anti-lookahead)

1. Data: `regime_journal.csv` kedua lane (RH n≈594, SOL n≈132), urut ts.
2. Replay G1+G2 vs baseline (tanpa guard): size multiplier diterapkan ke
   `usd` exit berikutnya sesuai state guard saat BUY-nya.
3. Split waktu OOS: kalibrasi streak threshold di paruh pertama data,
   vonis di paruh kedua (aturan user: aturan baru wajib OOS split-waktu).
4. Metrik vonis: Δ net $ (guard − baseline), Δ maxDD, jumlah entry ter-skip,
   jumlah entry size-50% yang ternyata win (cost) / loss (benefit).
5. **Vonis LOLOS** hanya jika: net OOS ≥ baseline (tidak mengurangi profit)
   DAN maxDD membaik ATAU net membaik signifikan. Selain itu → TIDAK
   DIPASANG, catat di docs sebagai uji gagal.

## 4. Angka dasar (terukur 01/12, dari _probe_streak.py)

| Lane | n exit | worst streak | beban kumulatif streak terburuk |
|---|---|---|---|
| RH | 594 | 15 | −2 pts (SL kecil, bukan DD besar) |
| SOL | 132 | 6 | ±0 pts |
| Playbook | 4 pool | 1 | tidak relevan |

## 5. Risiko yang diakui di depan

- streak di regime banyak berupa trailing-exit rugi TIPIS (−3% s/d −8%);
  memotong size justru mengecilkan recovery win yang biasanya +12-28%.
- Guard melindungi psikologi operator lebih dari PnL sistem (angka §4:
  beban streak terburuk RH cuma −2 pts) → nilai utamanya anti-revenge-trading.

## 6. HASIL UJI REPLAY (01/12, k83_replay_v2.py, source di _konsol_sol_audit)

G1 streak≥3 → size 50% · G2 streak≥5 → cooldown 24 jam (skip entry baru,
posisi open tetap dikelola). Baseline = tanpa guard. OOS = paruh kedua data.

| Segmen | n | Net baseline | Net guard | Δ | maxDD base→guard | skip/half |
|---|---|---|---|---|---|---|
| RH FULL | 594 | −$18.747 | −$16.271 | **+$2.477** | −$19.673→−$17.121 | 81/101 |
| RH OOS-half2 | 297 | −$6.255 | −$4.393 | **+$1.863** | −$9.615→−$7.153 | 46/47 |
| SOL FULL | 132 | +$23 | +$21 | −$2 | −$223→−$216 | 9/19 |
| SOL OOS-half2 | 66 | +$125 | +$141 | **+$16** | −$148→−$117 | 6/9 |

## 7. VONIS (menurut kriteria §3, ditulis sebelum uji)

- **RH: LOLOS** — net OOS membaik +$1.863 (dari −$6.255 jadi −$4.393, −30%
  lebih kecil ruginya) DAN maxDD membaik $2,5k. Guard bekerja di lane yang
  streaknya memang panjang; skip/half ~30% entry terdampak tapi recovery
  tetap jalan (Δ positif berarti entry yang dilewatkan rata-rata rugi).
- **SOL: LOLOS tipis** — net OOS +$16, maxDD membaik $31. Δ kecil karena
  streak SOL pendek (worst 6) dan loss-nya tipis; guard tidak merugikan.
- **Playbook: DIKECUALIKAN** sesuai §1 (worst streak 1, tidak akan terpicu).

**Keputusan implement:** layak dipasang di ENGINE REGIME (kedua lane),
dengan parameter persis seperti yang diuji (3→50%, 5→cooldown 24j) — tanpa
tuning lanjutan agar tidak overfit hasil replay. Implementasi menunggu
persetujuan user; playbook tidak disentuh.

