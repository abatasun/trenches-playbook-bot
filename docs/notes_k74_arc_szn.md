# K74 — ARC DUNGEON SZN (tweet mage, 15/09)

**Sumber**: x.com/magersih/status/2099983482210730159 (98 likes, 7 replies)

## Isi tweet
Toolset buat ARC mainnet (chain LAIN, bukan RH):
- arcscreener.live — live token screener ARC (aktif, ramai)
- radardex.pro — DEX & token scanner
- circlewarp.fun/terminal — bridge
- arctools.fun/scan — rug check
Konteks: "dungeon szn" = periode airdrop farming ARC.

## Keputusan: JANGAN buka front ARC sekarang

Alasan:
1. Fleet 100% built khusus RH chain (RPC, router pons, GMGN, journal, gate, grading)
2. Porting ke ARC = RPC+router+backtest+wallet+journal baru = 2-3 minggu + risiko
3. Evaluasi #2/#3 menuju live RH sedang berjalan — fokus jangan pecah
4. Dungeon szn = airdrop farming meta, bukan trading edge kita

## Trigger pantau pasif (tanpa modal)
- Buka arcscreener.live sesekali — belajar ekosistem
- Kalau wallet Grade A (asteroid dll) terlihat main di ARC → sinyal ekspansi alami
- K17 whale-hunter + sumber ARC = post-eval, kalau likuiditas terbukti
- Mage (gegemage) & kreator PH lain mulai main ARC serius → bahas porting

## APPROVAL USER (15/09): OPSI A
User setuju: pantau pasif ARC via Opsi A (fetch arcscreener.live harian
→ snapshot token trending → deteksi momentum) — MULAI SETELAH
EVALUASI #2 (21/09). Opsi B (whale hunter ARC) hanya kalau ARC
terbukti likuid + insider Grade A mulai main kesana. Opsi C (porting
penuh) tidak dipertimbangkan sekarang.

## UPDATE (16/09): FOMO LIVE DI ARC DAY 1 — tweet @arc resmi
x.com/arc/status/2099936286044000517 (2.1K likes):
"Arc 🤝 @fomo — fomo will be live on Arc on day 1. fast,
social-first trading experience... everyday users can trade
on Arc immediately at launch."
→ ARC mendapat UI trading instan (FOMO) = likuiditas retail
  akan masuk cepat. Ekosistem dibangun serius PRE-mainnet-ramai.
→ Prioritas Opsi A NAIK: pantau ARC lebih sering (tetap pasif).
→ Trigger Opsi B: insider Grade A terlihat main ARC via FOMO.

## UPDATE 2 (16/09): RPC ARC RESMI DITEMUKAN — via tweet @arguspad
x.com/arguspad/status/2100005230561710460 "Argus on Arc Starter Kit":
- RPC: https://rpc.mainnet.arc.io ✓ LIVE & TERUJI (block 21M+)
- Chain ID 5042 · Currency: USDC (gas) · Explorer: arc-scan.org
- Bridge: jumper.xyz (Polymer fast, 0% premium) · Gas 25 gwei
- getLogs TANPA timeout limit RH (50K blocks OK!)
- eth_call/eth_getCode/eth_getLogs teruji (deeprock)

→ Prasyarat hilang kemarin SEKARANG ADA.
→ K75 upgrade roadmap: whale hunter ARC + wallet activity
  (getLogs) + insider-grade filter + watchlist ARC terpisah.
→ Estimasi 2-3 jam. Observasi murni dulu (tanpa eksekusi).

## UPDATE 3 (16/09): topfomoalerts — TIDAK PERLU build sekarang
t.me/topfomoalerts (diposting mage): alert TOP BUY/SELL whale FOMO
RH chain (nama + address + nilai + posisi). Format terstruktur.

Keputusan: TIDAK dibangun parser otomatis sekarang — LogWatcher
kita (semua SWAP router pons) sudah menangkap transaksi whale
FOMO di level on-chain; topfomoalerts hanya menambah label nama.
Nilai tambah = nice-to-have. Bisa dibangun (1-2 jam) post-eval
kalau live nanti butuh sinyal tambahan.

Contoh alert kemarin: Salem $20.4K → DEMOTHREE; Lasercat $10K →
Jacob; Swizzle posisi $55K ICOIN/LIGMA.

## DATA PUMP-CHECK (16/09 10:20): ARC = PRA-PUMP
Analisis penuh 100 token via /api/tokens (wei-level benar):
- Total vol 24h ekosistem: ~0 ETH (wei-level, ≈ $0)
- Total likuiditas: ~0 ETH · MCap terbesar: ~0 ETH
- Token trade <1j: 4 · <24j: 20 · graduated: 0
- Launch rate: 7 token/2 jam tapi langsung diam
- Bandingkan: 富贵 RH = $9.4M vol/hari — ARC total < 0.02% satu token RH

JAWABAN: BELUM ADA PUMP. ARC = pra-pump (pasar kosong).
→ Opsi A pantau pasif = jadwal TEPAT: kita memantau SEBELUM
  pump datang (FOMO live + airdrop). Bahan pembanding siap
  ketika pump mulai.

## UPDATE 4 (16/09 malam): ARC TRENCHES LIVE — whale hunter diperluas
Tweet @StarPlatinum_ (47 likes): DEX vol ARC $89.35M, 535,924 trades,
5,135 pools, 173,929 launchpads (2 yang winning: Argus + ?)
$ARGUS dashboard: $0.0288, +872% 24h, MCap $27.59M, vol $14.11M/hari,
6,323 holders, deflationary 1% burn ($1.24M burned, 43.1M token).

KOREKSIAN: "ARC pra-pump" kemarin SALAH — arcscreener /api/tokens
hanya cover bonding launchpads; trading $14M/hari di pool V3 mainnet.
Lesson: satu API ≠ seluruh pasar.

K77-2 (9d1b27d): whale hunter + extra watchlist pools (ARGUS, 富贵,
JACOB, DEMOTHREE) = 14 pool. Whale besar terdeteksi: 0x8f10b468
akumulasi 富贵 1e28 units; 0x6119207e 4.5e27. 富贵 = lintas chain
(RH + ARC) — token yang sama yang jackpot mirror kita!

Status: ARC observasi operational penuh. Data menumpuk tiap 6 jam.

## UPDATE 5 (16/09 malam): tweet @bandosei — guide + data RadarDEX
Guide bridge: relay.link (0% fee USDC→USDC), jumper.xyz,
bridge.usdc.com (official Circle bridge — ARC = chain Circle!)

RadarDEX 7D: 25,590 tokens · $132.08M vol · $61.25M liq · 855.7K tx
Trending 24h: USDC-meme +83,557% · ARCAT +483% · PCH +356%
Top mcap: ARGUS $20.67M · TOLLY $14.25M (OG) · COOL $6.03M (OG)

Insight:
1. RadarDEX punya OG/NEW badge = sistem grading identik dgn kita
2. ARC = chain milik CIRCLE (stablecoin issuer) — legitimasi besar
3. ⚠️ Token bernama "USDC" (meme) +83K% = impersonator pattern —
   hati-hati (sama dgn 富贵 duplikat RH)

## UPDATE 6 (16/09 malam): KONFIRMASI RESMI @arc — MAINNET LIVE
Tweet resmi @arc (di-quote @gardenersbed): "Arc Mainnet is live.
The Economic OS for the internet is online and onchain. An open
internet platform for the world's financial markets, real-time
value movement, and agentic economic activity."

Kata kunci: "AGENTIC ECONOMIC ACTIVITY" = ARC resmi menyapu
AI agent sebagai peserta ekonomi → bot trading di ARC DIDUKUNG
positioning resmi chain (bukan abu-abu).
→ Fleet observasi kita selaras dgn arah resmi chain.

## K77-3 (16/09 malam): LACAKAN WHALE & INSIDER $ARGUS
Kontrak ARGUS resmi terverifikasi (eth_call): 0xece5ca8b…12cb3c
(symbol ARGUS, name Argus, supply 1B). Pool utama V3:
0x6A3bAcAa6493734c1Ac221EBF42CF530A96C1e02 (liq $1.5M, dexscreener).

Flow 26 menit: 914 swaps! BUYERS: 0xb6a575ed 2.13M ARGUS ($55K),
0x5dd2b43e 1.78M, 0x7438d0aa 1.05M. SELLERS: 0x8f10b468 2.62M ($68K).

TEMUAN KUNCI: SEMUA 10 wallet aktif = KONTRAK (bukan EOA),
native 0. → Aggregator/MEV-bot, bukan insider manusia.
Bot 0x53dea4f7 multi-token (富贵+C+ARGUS) = arbitrage pattern.
Belum ada whale-EOA (insider manusia) — retail belum masuk
(FOMO day-1). Pantau: whale-EOA akan muncul post-airdrop claim.

## UPDATE 7 (16/09): tweet @FSkifor — ARC funding + watchlist 10 proyek
Klaim (unverified): investasi $222M — Circle, a16z, Haum Ventures.
USDC = gas. Institutions on validators. MAINNET = 16 SEPTEMBER (hari ini!)

Watchlist 10 proyek ekosistem: TollyLabs (locked USDC pools, #2 mcap),
circlewarp (curve+CCTP), TowerExchange (aggregator), lunexfinance
(stableswap), lunya_io, ArclingsNFT, Orixaxyz, BlockradarHQ,
hinkal_protocol, bananagun.
Filosofi: "Platform tokens first. Memes with real volume second."

Arti untuk fleet: mainnet Arc = HARI INI → timing observasi kita
sempurna (pasang pas hari mainnet). TOLLY = kandidat whale-watch
berikutnya. Klaim funding = unverified, tidak mengubah keputusan.

## UPDATE 8 (16/09): tweet @0xValmir (243 likes) — ARC prep + OPENSEA!
- Bridge: bridge.usdc.com · MemecoinBOT: basedbot.app
- 🔑 "OpenSea backing ARC from day 1" (unverified — tunggu
  konfirmasi OpenSea sendiri; kalau benar = sinyal terbesar)
- Launchpads konsensus komunitas (3 daftar berbeda): TollyLabs,
  Arguspad, circlewarp muncul di SEMUA → watchlist K77-2 sudah benar
- Launchpad lain: liftdotfun, akadotfun, Fliptfun, minarafun
- NFT watchlist: AKA (muncul di 2 kategori = proyek sentral),
  Arclings, Orixa, Onchain Sharc, Arc Citizens, Kynera, Arc Terminals

## LP DI ARC (16/09): SUDAH ADA & LENGGAP
DefiLlama chain "Arc" TVL $308M. Protocols live di ARC:
Uniswap V3 ($14.38M — pool ARGUS kita), V4, V2, Curve,
Morpho Blue (lending), Aave V4, Aerodrome Slipstream.
Cross-check: RadarDEX $61.25M liq + ARGUS pool $1.5M = konsisten.

Untuk LP user (lpagent.io): format V3 = position NFT (sama dgn
RH/Base). USDC = gas & pair utama (stableswap IL rendah).
Risiko: token ARC <24 jam + serial deployer (89 token!) →
meme pool = risiko rug likuiditas. Mulai stableswap/circlewarp
kalau mau LP, bukan meme pool. Tetap: eval#2 dulu.


## K74 update 9 (17/09): circletrenches.com — FOMO ARC live tape
- Tweet @Degenerate_DeFi: "watch top fomo traders on Arc in real time" → circletrenches.com
- "circletrenches — live fomo.family trader tape": real-time buy/sell tape top traders fomo.family di ARC
- Fitur: session 1h/24h/7d/30d/all, filter buys/sells/size/mcap, hotkeys (s sound/t stocks/f follow/c clean), profil → fomo.family/profile/{handle}
- Teknis: WebSocket internal (/ws), backend rujuk robinhoodchain.blockscout.com (API v2 403 publik); tracked wallets TIDAK di frontend (server-side)
- VALIDASI: konsep FOMO-alert kita = arah benar & ada pasar. fomo.family = "pump.fun-nya ARC"
- Opsi post-eval #2: (A) pantau tape via cron; (B) bangun top-ARC-traders sendiri via LogWatcher SWAP V3 aggregate 24h → ranking wallet (data proprietary); (C) catat saja
- Keputusan: observasi; opsi B paling bernilai post-eval #2


## K74 update 10 (17/09): @0xCB27 — ARC Day 1 ecosystem review (25540 followers)
Tweet: "Day 1 of @arc — Launchpad PvP + DEX/Terminal PvP" — review lengkap semua infra ARC:

LAUNCHPAD:
- $ARGUS @Arguspad: DOWN (traffic/infra belum siap?) — apakah tetap #1?
- $LONG @Longdotsupply: fully working, #1 memestock launchpad, MC ±1/5 ARGUS → "repricing soon?"
- $LIFT @liftdotfun: laggy tapi jalan, volume rendah kecuali token utama
- $MINARA @minarafun: site OK, likuiditas+aktivitas rendah, masih early
- $CREO @creodotfamily: site OK, #1 AI launchpad, masih early
- @actfunxyz: RUGGED ☠️
- Juga Day-1: @o1_exchange, @TradePools

DEX/TERMINAL:
- $TOLLY @TollyLabs: feed lagging, FDV $10M "mahal?"
- @ArcDEXScan: bagus, semua jalan, belum ada token (potensi airdrop?)
- @BasedBot: fully working — terbaik utk private trading, sniping, copytrading
- @fomo: fully working, kadang laggy, terbaik utk social trading

RELEVANSI FLEET:
- Konsisten dgn K74 upd 8 (launchpad 3/3 TollyLabs/Arguspad/circlewarp) — tambahan: LONG, LIFT, MINARA, CREO
- watchlist kandidat: $LONG (memestock #1, MC 1/5 ARGUS), ArcDEXScan (no token = airdrop play)
- @BasedBot = copytrading ARC (catat: bila suatu saat perlu tooling)
- actfunxyz = RUGGED → tambah ke daftar hindari


## ARC LP INTELLIGENCE (19/09): scan live Mint/IncreaseLiquidity events
- Window: blok 21619598-21624729 (±1-2 jam), 125 LP events (68 Mint + 57 IncLiq).
- Ranking wallet LP aktif:
  1. 0x39654a85a4c05127f5fd6ed22caec077a0fb1377 — 55 mints (dominan), kontrak
     LP-bot tight-range (target K78 tracker), pools ARGUS/USDC.
  2. 0xc84bb45d43cd25d02b83b4c085eaa4e08da8f473 — 10 mints, kontrak, pools
     cirBTC/USDC + USDC/EURC + WETH/USDC = STABLE/BTC LP konservatif.
     Kandidat watchlist LP intelligence (observasi pola pool & range).
  3. 0xc0d7b5c7d57abeccb244ce9b74be7e5ae2ec8f50, 0x2743b771659fd9ce13970d7367e7e84af6a31049,
     0x300f5f2861ef0d9d3c6b812797c0a4c8b15c86a8 — masing2 1 mint ( ocasional).
- Insight: LP ARC didominasi kontrak/bot (81% mints dari 2 bot). EOA manual hampir nol.


## KOREKSI ARC LP INTELLIGENCE (19/09, koreksi user)
- 0x39654a85... = NFPM (Nonfungible Position Manager) protokol Uniswap V3
  di ARC — BUKAN wallet pemain. Parsing owner sebelumnya SALAH (ambil dari
  data word; yang benar = ownerOf(tokenId) per posisi).
- 0xc84bb45d... = juga NFPM (periphery lain). Keduanya infrastruktur.
- OWNER POSISI ASLI (via ownerOf, 88 tokenId / 5000 blok):
  0x826d695e64a44c0347982eda6d3183f12eb1ac4f — 39 posisi (kontrak bot wrapper)
  0x4a893fd3c527edbab8f8580fd92b0ede9c19dc7e — 3
  0xe20e4297759597da75c8998ee76ec900600ad920 — 3
  0x4c3b5f970d35fb4d7d2d4b883a82fce93b0ec86b — 2
  + 13 wallet lain 1 posisi (17 owner unik).
- Rotasi LP sangat cepat: 92 IncLiq vs 343 DecLiq (5000 blok); posisi aktif
  dari sample = 0 (semua sudah ditutup < beberapa jam).
- LESSON: event Mint V3 owner = DATA word pertama; NFPM IncreaseLiquidity
  owner tidak ada di event — wajib ownerOf() per tokenId.


## ROBINHOOD CHAIN POOL SCAN (19/09): LP aktif + APR
- 9.295 swap events / 6000 blok. Pool top:
  0x52e65b17 WETH/USDG (V4!) — 4.034 swaps, volume $3.57M USDG,
  TVL $15M (sisi USDG). Avg swap $885, median $143.
- APR est: 100-150% (fee 0.035-0.3%, window 0.5-6j).
- Pool lain: WETH/USDG x3 (357/261/216), WETH/AI 321, GME/USDG 309,
  WETH/BRUNO 254.
- INSIGHT: pool teraktif = BLUE CHIP pair (WETH/USDG), bukan memecoin!
  IL rendah + fee flow konsisten = profil LP paling konservatif.
- 0x7a351689 revert = V4 singleton pattern (poolId di topics, bukan address).
- Lessoni teknis: Robinhood V4 pool Swap event = 5 data words (bukan 3),
  amount1 = USDG side (6 dec, signed).
