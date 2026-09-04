# Catatan Strategi: FOMO-Holdings Screen (0xKevin00, 04/09/2026)

> Sumber: https://x.com/0xkevin00/status/2095807940309741858
> Disimpan untuk dipelajari & dibuktikan dgn data journal kita (K37 related!)

## Strategi (diterjemahkan dari bahasa Mandarin)

"Resep main Robinhood Chain: cari token dengan FOMO holdings > 20%.
Observasi 3 hari, JANGAN sentuh bonding curve (内盘/internal).
Formula ini winrate-nya tinggi:

1. Di EXTERNAL market (外盘/AMM), cari token dgn market cap $300-500K ke atas
2. Kuncinya: statistik token-token tsb, lalu paste CA ke website
   **Windvane 风向 (fomo zone)** → lihat **FOMO holdings %**
3. **>15% = boleh beli, >20% = buy berani (勇勇买)**"

## Contoh yang diberikan (screenshot Windvane)

Token: **MEME** (A Meme Coin, AMC) — CA 0x385f...1e18 (Robinhood Chain)
- FOMO holdings: **≥27,0%** ($27M dari MC $101M, 98/7598 wallets)
- FOMO holder count: 7.598
- Umur 12 jam, +467% sejak listing, vol24 $139M
- Harga 1h: −33,8% (pasca-surge koreksi)
- KOL thesis: frankdegods +$1.1M, OldTastyDove +$280K

## Relevansi dgn sistem kita

### ⚡ KEBALIKAN dari K37!
- K37 (kita): Δholders >150/cycle saat ENTRY = FOMO crowd baru masuk
  di puncak → BLOK (beli top fomo = rugi)
- 0xKevin00: **FOMO holdings SHARE besar (>15-20%) SEBELUM beli** =
  wallet fomo sudah akumulasi duluan → IKUT beli (mereka anchor harga)

Bukan kontradiksi — beda variabel:
- K37: KECEPATAN perubahan holders saat entry (fomo sedang terjadi = top)
- Kevin: BASIS SHARE wallet fomo dari total supply (komunitas kuat = lantai)

### Validasi cross-reference
- MEME CA di screenshot = token yang dipantau kemarin (0x385F...1e18)
- Windvane data: FOMO share ≥27% → lolos filter Kevin (>20%)
- Kondisi: $101M MC, sudah p satu round, koreksi −33,8% 1h

## Yang perlu dibuktikan (action items)
1. Apakah ada sumber FOMO-share % yang bisa diakses API?
   (Windvane = website CN, cek: windvane / fomo zone endpoint)
   - GMGN wallet_tags_stat punya fomo-related tags? (kita sudah fetch)
2. Backtest: token dgn fomo-share tinggi vs rendah — mana yang winrate lebih
   tinggi di journal kita? (butuh data fomo share historis — belum ada)
3. Hubungan dgn K37: bisa jadi 2-gate komplementer:
   - K37 blok Δholders spike saat entry (fomo sedang terjadi)
   - Fomo-share filter: share fomo >15-20% dari supply (fomo sudah menetap)
   - Kombinasi: fomo share tinggi + Δholders tenang = sweet spot?
4. MC window $300-500K+ sesuai dgn C_POSTPUMP kita (mikro tapi sudah AMM)

## Status
- Disimpan: 04/09/2026
- Belum dibuktikan dgn data journal (butuh data fomo-share)
- Kandidat K38: fomo-share screen (butuh sumber data dulu)
