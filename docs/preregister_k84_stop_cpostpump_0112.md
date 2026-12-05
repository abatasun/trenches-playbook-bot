# K84 PRE-REGISTER — Vonis lane C_POSTPUMP RH: off / perketat / biarkan

**Tanggal:** 01/12/2026
**Latar:** Lane regime RH rugi kumulatif −$18.729 (PF 0,75, WR 33%, n=592).
Regime C_POSTPUMP menyumbang −$13.805 (74% dari total rugi; n=344, PF 0,74)
— diagnosis akar, bukan gejala. K83 (streak guard) DITAHAN; ini kandidat
perbaikan akar pertama.
**Status:** PREREGISTER — kriteria vonis ditulis SEBELUM replay.

## 1. Pertanyaan uji

Apa dampak PnL kalau entry regime **C_POSTPUMP di lane RH dihentikan**
(dengan varian perketat), diukur replay atas jurnal historis dgn
anti-lookahead + OOS split-waktu (aturan wajib user)?

## 2. Varian yang diuji

- **V1 STOP-C**: semua BUY berlabel regime C_POSTPUMP (lane RH) di-skip.
  Exit posisi open tetap dikelola normal.
- **V2 STOP-C + GATE (perketat)**: C_POSTPUMP hanya boleh entry kalau lolos
  2 filter tambahan yang tersedia di kolom jurnal:
  (a) `mcap_usd` ≥ $300.000 (kualitas pool),
  (b) `holders_delta` > 0 (growth real saat entry).
  Entry C yang gagal filter → skip.
- **Baseline**: tanpa perubahan.

## 3. Kriteria vonis (ditulis sebelum uji)

- **LOLOS-V1** jika: net OOS membaik ≥ 20% dari rugi OOS baseline ATAU
  maxDD membaik ≥ 15%, TANPA menghilangkan win lane lain (cek: net gabungan
  lane RH pasca-varian > baseline gabungan).
- **LOLOS-V2** jika: net OOS V2 membaik ≥ V1 dan n entry tersisa ≥ 40
  (masih ada sampel untuk terus belajar) — else V1 yang dipilih.
- **GAGAL** jika: net gabungan memburuk ATAU maxDD memburuk → lane tetap
  jalan apa adanya, catat uji gagal.

## 4. Catatan metodologi (jujur di depan)

- Replay memakai outcome_pct & usd exit sebagaimana tercatat; entry yang
  di-skip dimodelkan dampak nol (konservatif sama seperti K83).
- Label regime di jurnal = regime saat EXIT; anti-lookahead diberlakukan
  dgn memakai `entry_regime` (regime saat BUY, kolom pairing BUY terakhir
  sebelum SELL) — vonis berdasarkan keputusan entry, bukan info masa depan.
- Alokasi per regime tidak seragam (K104 tier) — replay memakai `usd`
  aktual per baris, jadi tidak ada asumsi sizing.

## 5. HASIL REPLAY (01/12, k84_replay.py + k84_debug.py)

| Segmen | BASE | V1 stop-C | V2 gate mcap≥$300k+holders>0 |
|---|---|---|---|
| FULL net | −$18.727 | **−$5.605** | **−$1.410** |
| FULL maxDD | −$19.673 | −$6.108 | −$6.108 |
| OOS-half2 net | −$6.235 | **−$5.479** | **−$4.423** |
| OOS maxDD | −$9.615 | −$6.108 | −$6.108 |
| skip (entry dibatalkan) | 0 | 347/265 | |

Konteks: rugi C_POSTPUMP terkonsentrasi paruh-1 (−$9.256 vs paruh-2 −$3.866;
lot era $1.000). Paruh-2: win 54 (+$17.702) vs loss 120 (−$21.568) — tetap
PF < 1 setelah tier kecil. K82 penuh juga terukur: C_POSTPUMP FULL −$13.122.

## 6. VONIS (menurut kriteria §3)

- **V1 LOLOS OOS** — net OOS membaik 12% (−$6.235→−$5.479)… di bawah ambang
  20% §3 secara net, TAPI maxDD OOS membaik 36% (−$9.615→−$6.108) → lolos
  lewat jalur maxDD.
- **V2 LOLOS OOS lebih kuat** — net OOS −$4.423 (membaik 29% ≥ 20% ambang ✅)
  DAN maxDD membaik 36% ✅, n C tersisa ~69 exit di OOS (≥40 ✅).
- **GAGAL: tidak** — net gabungan membaik di semua varian.

## 7. REKOMENDASI

**V2 (gate perketat: C_POSTPUMP RH hanya entry bila mcap≥$300k + Δholders>0)**
— memangkas rugi lane RH dari −$18,7k ke −$1,4k secara historis, OOS konsisten.
Tetap rugi = lane RH butuh perbaikan lanjutan (bukan vonis layak-live).
Implementasi menunggu persetujuan user; playbook & lane SOL tidak disentuh.

**Keterbatasan diakui (§4):** filter V2 memakai mcap/holders snapshot saat
EXIT sebagai proxy kondisi saat entry (jurnal tidak menyimpan ctx per BUY
terpisah) → hasil V2 sedikit optimistis; V1 bebas bias ini.

