# K55-Note — Postan xmayeth: Live Tape Reader + Wallet Ranking (Polymarket)

**Tanggal**: 09/09/2026
**Sumber**: https://x.com/xmayeth/status/2097353166698504674
**Klaim**: "two free services... built my Polymarket strategies on, the ones
paying me around $10,000 a month" (klaim PnL — ambil dgn garam; yang diuji:
teknologinya)

---

## 1. Dua layanan yang di-share

### 1a. Loxley — github.com/shmidtqq65/loxley
Repo yang SAMA dgn postan shmidtqq (2097361827470422226) — ekosistem postan
RH-chain saling quote. Sudah diaudit penuh (lihat bagian K55-audit di bawah).

### 1b. poly_data (TIDAK di-publish)
Live tape reader Polymarket, dari screenshot video:
- `ticker_frame.py` (Python, terminal 98×31)
- Live fills on-chain real-time: `waktu | wallet | BUY/SELL @px | nilai | pasar`
- Header: `poly_data ● live tape · Polymarket on-chain — fills 20, scanned $406.3k`
- Tabel **"top wallets this session"** ranked by volume + fills + %sell
- Pola menonjol di video: SELL-cluster terkonsentrasi di harga 0.99-0.999
  (whale cash-out serentak di pasar hampir-pasti-menang):
  wallet 0xe361 menjual $386.6k / 8 fills dalam hitungan detik
- ⚠️ Tidak ada repo/link publik — tool pribadi, tidak bisa diaudit/dipakai

## 2. Verdict tools

| Tool | Bisa dipakai? | Alasan |
|---|---|---|
| Loxley | Ambil idenya saja | Sudah audit (K55-audit): kode bersih, tapi repo umur 2 hari + referral-monetized; kita sudah punya infrastruktur lebih dalam |
| poly_data | Tidak | Private + salah chain (Polymarket ≠ Robinhood) |

## 3. Transferable patterns (nilai sebenarnya dari postan)

1. **Live tape + wallet ranking per token** — pola yang sama dgn K52 S1
   (pyramid exhaustion): %seller vs %buyer + netflow ranking. Kita sudah
   punya 80% infra (K15/K17 whale-watch, robinhoodtrenches tape, GMGN
   traders). Yang belum: agregasi live-tape jadi ranking per-cycle.
   Kandidat K56 (kecil): tambahkan top-traders ranking ke ctx journal.

2. **SELL-cluster detection** — whale cash-out terkonsentrasi (banyak
   SELL serentak di harga tinggi) = versi prediction-market dari
   whale profit-taking (K52 S2). Implementasi murah: hitung SELL per
   menit dari tape; spike > N×baseline = sinyal exit.

3. **"Claude Code digs through data"** — workflow identik dgn fleet kita
   (LLM agent + on-chain data + plain-language). Validasi arah, bukan
   teknologi baru.

## 4. K55-audit — Loxley security review (ringkasan dari sesi audit 09/09)

- Repo: dibuat 07/09 (2 hari), 26 stars, 41 tests, MIT, runtime deps 0
  (vendor viem inline), 9.3MB
- Stack: CLI JS (cli/*.js) + desk HTML (index.html read-only)
- Security scan kode langsung: 0 eval/child_process; satu-satunya URL luar
  api.telegram.org (alert) + api.dexscreener.com (data); key di keystore
  scrypt(N=2^17)+AES-256-GCM, "never sent to any host but the RPC";
  kontrak yang dipanggil hanya pons v2 curve + Uniswap v4 router
- Fitur menonjol: DEV SOLD siren (exit seketika saat Transfer/CurveSell
  deployer) — **kita belum punya ini** → kandidat kajian kecil (murah:
  watch deployer wallet yang sudah tersimpan di K33 dev-stats)
- Red flag ringan: REF_AXIOM/REF_FOMO = referral monetization; `$LOXLEY`
  token placeholder masih commented-out di README — waspada kalau nanti launch
- Fitur bagus lain: launch-farm fingerprint (same dev-buy to the wei =
  FARM −25 refused) — setara K33 kita tapi lebih ketat

## 5. Action items

- [ ] Kandidat kecil (pasca-eval Senin): **dev-sold siren** — exit seketika
      saat deployer wallet tokens move (pola Loxley, data sudah ada di K33)
- [ ] Kandidat kecil: top-traders ranking per posisi ke ctx journal
      (memperkaya S1 K52, 1 call/posisi/cycle)
- [ ] Bukan prioritas: live-tape sendiri (robinhoodtrenches tape sudah
      memberi padanannya dgn delay yang masih bisa diterima)

## 6. Related

- K52 design DS: docs/notes_k52_distribution_score.md
- K53 TheMaran exit-liquidity: docs/notes_k53_maran_fomo_exit_liq.md
- K33 dev-stats: engine.py (ctx dev_launch_count/dev_creator_status)
