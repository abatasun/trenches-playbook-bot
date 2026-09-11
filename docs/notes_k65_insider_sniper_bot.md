# K65-DESIGN — Insider Sniper Bot (konsep 0xwhrrari → implementasi fleet)

**Sumber**: https://x.com/0xwhrrari/status/2098396189980807207
**Token bukti**: $JUGGERNAUT (0x39dBED3a2bd333467115dE45665cC57F813C4571, mcap $407M)
**Verifikasi on-chain**: docs/notes_k64_insider_sniper.md

---

## Konsep

Bot yang meng-alert/mirror saat **wallet insider-grade membeli token
yang sedang drawdown** (buying the bottom) — sebelum chart bergerak.

## Verifikasi JUGGERNAUT (penting: sandwich filter wajib)

Top 5 buyer 3 hari:
1. 0xb2b197c7 +415K — **insider asli** (167.6 ETH, WR 100%, 6 token saja)
2. 0x921a5003 +350K — trader aktif
3. 0xed50bdee +324K — **sandwich_bot** (MEV, WR 100% dari front-run)
4. 0xf2a0be59 +269K — **sandwich_bot** (MEV)
5. 0x6455327f +171K — fresh

Tanpa sandwich filter, 40% "insider" adalah bot MEV.

## Komponen bot

| # | Komponen | Status | Effort |
|---|---|---|---|
| 1 | Whale flow detection | ✅ K63c | 0 |
| 2 | Insider-grade flag (WR~100% + bal besar + konsentrasi sedikit) | baru | 30m |
| 3 | Sandwich/MEV filter (exclude tag sandwich_bot) | baru (wajib) | 30m |
| 4 | Bottom signal (insider beli + drawdown ≥25% dari 24h-high) | baru | 1h |
| 5 | Paper execution (jalur C "insider-sniper" di K58) | pola ada | 30m |
| 6 | Live execution | T3, keputusan user | setelah paper proof |

## Insider-grade kriteria (draft)

- WR lifetime ≥ 90% (atau 100% dgn n≥3)
- ETH balance ≥ 10 ETH (modal besar)
- Token count ≤ 10 (konsentrasi = conviksi)
- BUKAN tag sandwich_bot/mev
- Bukan kontrak (EOA)

Contoh terverifikasi: 0xb2b197c7 (167.6 ETH, WR 100%, 6 token).

## Roadmap

```
T1-paper (jalur C insider-sniper di K58) → T2 evaluasi PF/WR
→ T3 live kecil (burner, $50-100/posisi, key user)
```

## Related
- K64 verifikasi: docs/notes_k64_insider_sniper.md
- K58 follower paper dual-path
- K63b consensus ranking
- K62 single-sided LP (bottom-akumulasi pasif)
