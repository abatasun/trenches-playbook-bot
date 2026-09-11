# K65b — Audit repo SNIPE (0xwhrari) — "code asli" dari tweet insider sniper

**Repo**: https://github.com/0xwhrari/SNIPE
**Tanggal dibuat**: 10/09/2026 (2 hari sebelum tweet) · MIT · 27 stars
**Stack**: Node.js/ESM, ANSI TUI (terminal UI), 22 files

---

## Apa yang dia klaim vs isi repo

Klaim tweet: "sniper saya menangkap insiders buying the bottom → alert
sebelum chart bergerak".

## TEMUAN AUDIT (baca source langsung)

### Yang ADA di repo
- TUI terminal bagus (ANSI 4-pane, keyboard-first) ✓
- Rules engine LOCK/TRACK/DROP — 10 gate (BURST10, TOPW≥3, WALLETQ≥72,
  FLOW≥0.25ETH, AUDIT≥68, AI≥70, LIQ≥$9K, TOP10<35%, RISK, DEPLOY) ✓
- Paper execution + session budget (0.6 ETH, TP +70% SL -24% trail 18%) ✓
- Pons adapter (ponspad.app API) — satu-satunya data LIVE ✓

### Yang TIDAK ADA / FAKTA PENTING
1. **data.mjs = 216 chars, cuma seed.json loader** — TIDAK ADA live
   collector, TIDAK ADA getLogs, TIDAK ADA RPC call
2. **runtime.mjs: `score = 52 + Math.random()*42`** — smart-wallet score,
   audit, liquidity, top10 SEMUA RANDOM NUMBER untuk token non-Pons!
3. README sendiri mengakui: `[ ] live RH contract/swap collector`
   `[ ] live GMGN enrichment` — checklist BELUM DIBUAT
4. GMGN/fomo = "adapter slot" kosong, "not presented as live provider data"

### Kesimpulan teknis

Alat di tweet TIDAK BISA menghasilkan alert "insiders buying the bottom"
yang real — data smart-wallet-nya adalah **angka acak**. Video di tweet
menampilkan TUI yang keren, tapi belakangannya seed + random.

## Nilai yang bisa diambil dari repo (fair)

1. Rules engine LOCK/TRACK/DROP — struktur gate bagus (inspirasi T2 gate)
2. Session budget + max open + TP/SL/trail defaults — risk model rapi
3. Pons adapter pattern — untuk identity launch

## Perbandingan dengan Insider Sniper kita (K65a)

| Aspek | SNIPE (repo) | Insider Sniper kita |
|---|---|---|
| Data wallet | **random 52-94** | GMGN stats + on-chain whale flow REAL |
| Insider verification | tidak ada | WR≥90% + bal≥10ETH + ≤10 tok + EOA |
| Sandwich/MEV filter | tidak ada | ✅ ada (K64 lesson) |
| Live on-chain data | Pons identity saja (wallet = random) | getLogs transfer/SWAP REAL |
| Paper execution | ada | ada (K58 journal) |
| Verifikasi klaim | tweet + TUI | on-chain dibedah sendiri |

**Bottom line**: repo-nya ALAT DEMO — TUI selesai, datanya belum.
Bot insider sniper kita justru memiliki data live yang repo ini
belum punya (whale flow on-chain + GMGN stats).

## Related
- K64 verifikasi tweet, K65a implementasi insider sniper
