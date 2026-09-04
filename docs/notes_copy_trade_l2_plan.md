# Catatan: Copy-Trade Whale — Rencana Level 2 (analisis 04/09/2026)

> Sumber analisa: robinhoodtrenches.com /api/tape + fomo.family.
> Latar: pertanyaan "copy-paste trade mereka apa bisa?"

## Kesimpulan analisis teknis

Copy eksekusi mentah dari tape = TIDAK menguntungkan:

| Komponen | Realita |
|---|---|
| Freshness tape | median 15,5 menit delay (terbaru 1,4 mnt) |
| Kecepatan copy-trade sungguhan | 2-5 detik (sniper bot) |
| Data yang tidak tersedia | slippage, gas, ukuran posisi whale, saldo |
| Harga 4 menit di memecoin | sudah bergerak 5-30% |

→ Membeli 4 menit setelah whale = membeli harga yang sudah naik =
  menjadi exit liquidity untuk whale (persis peringatan PDF playbook).

## Jalur yang tersedia

### Jalur 1 — fomo.family resmi (real money, real-time)
Tape berasal dari fomo.family (platform copy-trading RH). Mereka punya
fitur follow trader resmi: eksekusi real-time saat whale buy, 1-click.
- ✅ Eksekusi real-time, tanpa bikin infrastruktur
- ❌ Dana nyata, mainnet — bukan paper; biaya platform tak diketahui
- ❌ Di luar sistem paper kita (regel: no live trading credentials)

### Jalur 2 — copy SINYAL bukan eksekusi (SUDAH LIVE = K38)
Whale akumulasi beruntun + konsisten (contoh MEME: 12 buy $217K tanpa
sell dalam 6 menit) = sinyal "tempat yang tepat". Regime engine yang
menentukan timing entry via C_POSTPUMP retracement — bukan chase.
- ✅ Paper-safe, sudah jalan, data terkumpul untuk evaluasi
- ❌ Telat 4 menit dari whale — tapi masuk dgn filter & harga terbentuk

### Jalur 3 — copy INTENT (level 2, kondisional)
Pilih 3-5 whale dari /api/traders dgn filter: win_rate > 50%,
realized_pnl > 0, closed_trades >= 3.
→ Saat mereka akumulasi BERTAHAP (>= 3 buy terpisah, bukan 1 dump besar)
   di token yang belum kita track → kandidat COPY_INTENT di journal.
→ Entry saat koreksi (retrace), bukan saat whale beli.
- Butuh: pembukuan per-wallet akumulasi pattern (2-3 hari data dulu)

## Keputusan
1. K38 tetap jalan (mengumpulkan bukti whale-flow 3-5 hari)
2. Jalur 1 (fomo.family) TIDAK dieksekusi — melanggar paper-only rule
3. Jalur 3 (copy-intent) DITUNDA sampai:
   a. K38 membuktikan whale-flow memprediksi pump (evaluasi Senin+)
   b. Data per-wallet akumulasi cukup (n >= 10 pola)
4. Checklist verifikasi saat itu:
   - Whale-flow → harga naik dalam 24j? hitung rate
   - False positive rate (whale buy tapi turun)
   - Apakah retrace entry ala C_POSTPUMP lebih baik dari chase?

## Referensi
- robinhoodtrenches.com/api/tape + /api/traders (publik)
- docs/notes_robinhoodtrenches_tape.md (API detail)
- docs/strategy_notes_fomo_screen.md (0xKevin00 fomo-share)
- K36 COPY_WATCH (kandidat whale LP)
- K38 whale-tape discovery [W]
