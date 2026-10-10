# NOTE PRE-REGISTERED — VRAX (0x94641b) · C_POSTPUMP entry 30/09 17:09 WIB

Ditulis SEBELUM outcome diketahui (anti post-hoc bias). Jangan edit bagian prediksi
setelah SELL muncul — tambahkan bagian "VERDICT" di bawah.

## Fakta entry
- Token: 0x94641b97010608c3827fb058074889f19868ff33 (VRAX), chain Robinhood
- Pool bot: 0xa1ac13f3ddc036a0de · https://dexscreener.com/robinhood/0x94641b97010608c3827fb058074889f19868ff33
- Entry: $0,003333 @ 30/09 17:09 · size $1.000 (paper) · open #8
- mcap $3,35M (lolos K89 ≥$500k + K90 ≥$1M & ΔH>0) · liq pool $159k (size = 0,6% liq, aman)
- Profil setup: retrace pasca-pump 56,4% · absorb 3 bar · TANPA pola distribusi Type-2 (K13 tidak trigger)
- Konteks pasar: 300-640 skip distribusi/hari, ini entry pertama sejak 27/09

## Level exit (MICRO config, exit rules K13/K30b/K45/K68)
- Cutloss dini: MFE <10% setelah 2 bar → exit -12% (bar-based)
- SL -35% = $0,002167 — live-check SETIAP cycle ±15 mnt, TANPA konfirmasi (proteksi)
- TP +40% = $0,004666 — perlu konfirmasi 2 cycle berurutan
- Trailing 15% dari peak-live (K68 fast trail 8% jika MFE ≥15% dalam ≤2 bar) — konfirmasi 2 cycle
- Timeout 24 bar (±4 hari)
- PENTING: trail_peak di-update dari HARGA LIVE per cycle, bukan high bar 4H → spike
  sesaat di bar (high $0,0077 = 2,3× entry) kemungkinan TIDAK masuk peak; MFE bar-based
  tetap menghitungnya untuk cutloss-dini (MFE ≥10% = cutloss dini OFF)

## JIKA PROFIT (+%)
Baca urutan penyebab dari TAG exit di journal:
1. **TP (+40%)** → setup retrace-absorb bekerja: entry di koreksi dalam uptrend pasca-pump,
   mcap $3M+ memberi ruang naik. Bukti pendukung yang harus dicek: bars_to_mfe kecil (≤4),
   exit via live-TP konfirmasi 2-cycle (bukan spike sesaat)
2. **Trailing** → MFE besar lalu give-back 15%: profit REAL tapi setup "peak escape" gagal
   tertangkap TP — cek berapa % giveback dari MFE; kalau >30p, catat sebagai bahan evaluasi
   trailing 15% (jangan ubah dari 1 kasus)
3. **Kalau profit TAPI token masih bisa TP penuh** → konfirmasi 2-cycle mungkin terlalu
   lambat; bandingkan exit price vs TP price
Arti strategis: validasi pertama jalur C pasca-K90/K92 dengan entry BARU (sampel eval manual
K89 butuh n≥20 close entry baru — ini close #2-nya setelah 27/09)

## JIKA LOSS (-%)
Baca tag exit, artinya berbeda:
1. **SL -35% / live-SL** → retrace 56% ini bukan akumulasi, melainkan fase distribusi lanjutan
   yang lolos K13 karena pola lower-highs belum terbentuk saat entry. Implikasi: K13 punya
   blind-spot ke "distribusi dini tanpa lower-highs" — JANGAN langsung cari gate baru dari
   1 kasus; catat dan kumpulkan sampel (min. 5) sebelum proposal
2. **Cutloss -12% (MFE <10% dalam 2 bar)** → token mati segera setelah entry (no follow-through);
   konteks pasar distribusi = turunnya cepat. Paling "murah" dari semua loss
3. **Trailing-minus** → MFE ≥10% lalu berbalik: token sempat hidup, timing exit standar;
   loss ini biaya normal strategi, bukan sinyal bug
4. **APAPUN tag-nya: cek dulu biaya eksekusi** — entry_cost_pct + exit_cost_pct median C ≈ 3,9%.
   Loss kecil (-5 s/d -12%) bisa murni cost, bukan kegagalan setup
5. Sanity: kalau loss > -35% padahal SL -35% → investigasi phantom/junk feed (pola NEAR/NUTFLEX
   di bot lain) sebelum menerima angka

## Yang TIDAK boleh disimpulkan dari 1 trade ini
- "Gate K90/K92 bagus/jelek" — n=1
- "Trailing 15% perlu diubah" — butuh replay (K90 lesson)
- "K13 blind-spot" — butuh ≥5 sampel pola sama

## VERDICT (diisi setelah SELL)
- exit_ts: 30/09 17:35
- exit_px: $0.003129
- tag: trail
- pnl_usd / pnl_pct: -
- mfe_pct / bars_to_mfe (dari journal row): -
- entry_cost_pct / exit_cost_pct: -
- penjelasan sesuai branch di atas: -
