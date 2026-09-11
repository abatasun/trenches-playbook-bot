# K64 — 0xwhrrari "Insider Sniper" JUGGERNAUT — verifikasi & implementasi

**Sumber**: https://x.com/0xwhrrari/status/2098396189980807207
**Token**: $JUGGERNAUT (0x39dBED3a2bd333467115dE45665cC57F813C4571)
**Klaim**: sniper menangkap "insiders buying the bottom" → alert sebelum chart bergerak → pump

---

## Verifikasi on-chain (top 5 net-accumulator 3 hari, 34.182 logs)

| Wallet | Net CME | Profil | Klasifikasi |
|---|---|---|---|
| 0xb2b197c7 | +415K | bal 167.6 ETH, WR 100%, hanya 6 token, hold 30h | **INSIDER ASLI** |
| 0x921a5003 | +350K | vol $1.1M, WR 40%, 37 token | trader aktif |
| 0xed50bdee | +324K | **tag sandwich_bot**, vol $25.7M, WR 100% | MEV BOT |
| 0xf2a0be59 | +269K | **tag sandwich_bot**, vol $16.8M | MEV BOT |
| 0x6455327f | +171K | fresh, fomo-tagged | spekulatif |

## Kesimpulan verifikasi

"Insiders buying the bottom" = **sebagian benar**. Yang membeli bottom:
1. Satu whale insider asli (167 ETH, WR 100%, konsentrasi 6 token)
2. **Dua sandwich bot MEV** — WR 100% mereka dari front-run order flow,
   bukan presisi. Tanpa filter, sinyal "insider" tercemar bot.

## Implementasi di fleet (3 komponen)

**A. Insider-grade flag** (murah — filter di consensus K63b):
wallet WR lifetime ~100% + balance besar + konsentrasi token sedikit
= "insider-grade". Alert kalau wallet ini beli token baru.

**B. Sandwich/MEV filter (wajib)**: exclude wallet tagged sandwich_bot
dari consensus. GMGN tags sudah menyediakan datanya.

**C. Bottom-detection via whale timing** (K62 development):
ukur entry whale vs 24h-high — whale masuk saat drawdown besar + hold
= sinyal bottom. Bukti nyata dari JUGGERNAUT.

## Related
- K63b consensus ranking (tools/consensus_ranking.py)
- K60e jackpot-dependent lesson
- K62 single-sided LP dip
