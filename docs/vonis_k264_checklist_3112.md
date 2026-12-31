# VONIS K264 — Checklist Komposit Pra-Entry RH: GUGUR di kriteria (blind)

Dibuat: 31/12 · Prereg: docs/prereg_k264_checklist_rh.md · Audit: oos_results/oos_k264_3112.json

## Hasil (pair FIFO 356, ctx>=4/5, net-cost 0,9%, notional $100)

| Kriteria | Desain (n=69) | Blind (n=287) | Vonis |
|---|---|---|---|
| median lolos-blok >= +$3 | +3.41$ LOLOS | +0.55$ GAGAL | ✗ |
| Σ blok < 0 | -47$ LOLOS | -28$ LOLOS | ✓ |
| WR blok <= lolos-10pp | 29% vs 32% GAGAL | 42% vs 48% GAGAL | ✗ |
| korban maks 1 win>=+$5 | 5 (Σ+105$) PELANGGARAN | 4 (Σ+50$) PELANGGARAN | ✗ |
| n kelas blok >= 100 | 28 GAGAL | 31 GAGAL | ✗ |

## Vonis: GUGUR — tidak jadi gate, tidak di-re-tune

Alasan struktural (bukan cuma angka):
1. **Checklist komposit tetap tidak membedakan winner/loser RH** — selisih median blind
   hanya +$0,55 (kriteria +$3), WR hanya -6pp (kriteria -10pp). Konsisten dengan OOS-1:
   fitur entry eksisting RH tidak memisahkan kualitas trade.
2. **Korban pelanggaran**: gate ini akan memblok 9 winner >= +$5 (5 desain + 4 blind,
   Σ +$155) — persis pola K260-korban yang membuat OOS kita ketat.
3. **Kelas blok terlalu kecil di desain** (n=28 < 100) — bahkan kriteria n gagal.
   Ctx coverage 44% memangkas sampel efektif dari 884 ke 356.

## Pelajaran dicatat

- Playbook SOL WR 67% datang dari DISIPLIN CHECKLIST 3/4 + universe meme retrace,
  bukan dari komposisi fiturnya. Menyalin checklist tanpa mengubah universe entry RH
  tidak mentransfer edge (OOS membuktikan).
- Ini menutup kandidat gate-entry RH dari fitur eksisting: 8 hipotesis (OOS-1 7 +
  K264 komposit) SEMUA gugur. Edge RH bukan di ENTRY FILTER — kandidat berikutnya
  tetap EXIT (K262 fast-cut shadow, data ±2 minggu).

## Yang tidak diubah

- Gate live RH: TIDAK berubah (K260+K261 tetap satu-satunya yang lolos tahun ini)
- Playbook SOL: TIDAK tersentuh — vonis ini tentang adopsi ke RH, bukan tentang
  kualitas playbook di habitat asalnya
