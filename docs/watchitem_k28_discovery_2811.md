# WATCH-ITEM K28 DISCOVERY — sumber entry smart-money regime-dependent (28/11/2026)

## Status: PANTAU — JANGAN ubah radar/entry. Vonis ulang saat cohort Okt-Nov >= 20 entry baru.

## Temuan 28/11 (read-only, jurnal regime_journal.csv)
K28 menandai token DISCOVERY (smart-money net-buy). 889 token unik pernah
ditandai → 85 sampai BUY.

Perbandingan outcome posisi (BUY pertama → SELL pertama, per token unik):

| sumber | posisi | Σ PnL | WR |
|---|---|---|---|
| discovery | 84 | **-$4.972** | 26/84 (31%) |
| non-discovery | 205 | -$4.072 | 71/205 (35%) |

Per bulan (pola BERBALIK — regime-dependent):
- **Sep**: disc 61 posisi **-$5.294** wr 26% vs non 148 posisi -$1.654 wr 34%
  → sinyal smart-money GAGAL total di bear Sep.
- **Okt**: disc 19 posisi **+$366** wr 47% vs non 51 posisi -$942 wr 39%
  → sinyal bekerja LEBIH BAIK dari rata-rata.
- Nov: disc n=4 / non n=6 — terlalu kecil.

## Interpretasi & kriteria vonis (terkunci sekarang, 28/11)
1. Hipotesis: radar K28 punya nilai DI REGIME TERTENTU saja (Okt regime lebih
   sehat); di bear dalam (Sep) smart-money buy ≠ alpha.
2. **Vonis LAYAK GATE-REGIME** bila cohort Okt+Nov baru mencapai n>=20 posisi
   disc DAN disc outperform non-disc di periode yang sama (Δ median outcome
   > 0) → kandidat: gate entry discovery hanya saat regime indikator sehat
   (definisi regime wajib pre-register terpisah sebelum diuji).
3. **Vonis NOISE** bila n>=20 dan disc TIDAK outperform → catat & tutup item.
4. JANGAN mematikan radar K28 hanya berdasar angka all-time — campuran Sep
   membuat angka itu menyesatkan (Simpson).
5. Re-run otomatis bisa dihitung dari jurnal (kueri sama dgn di atas); tidak
   butuh lane baru — data sudah tercatat.

## Catatan teknis
- Kueri: token dgn NOTE "DISCOVERY smart-money" sebelum BUY pertamanya;
  outcome = SELL pertama pasca BUY (usd, outcome_pct).
- Keterbatasan: korelasi bukan sebab-akibat — token discovery cenderung beda
  profil mcap/umur; pembanding non-disc juga memuat era berbeda.
- Rekap mentah sesi ini di chat 28/11; baseline angka di tabel atas terkunci.
