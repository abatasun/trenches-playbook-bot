# K162 — Peta celah bot regime: data & infra (10/11)

Pertanyaan operator: "apa celah bot — data apa yang kurang, infra apa yang
masih bolong?" Audit read-only; tidak ada perubahan.

## A. DATA — yang ada vs bolong

### Bolong/belum ada (urut dampak)
1. **Taker buy/sell split pada OHLCV** — bars 4h = OHLCV agregat, tanpa
   pembeli/penjual agresif. Sudah diakui K139 (feed tanpa split taker);
   bs_entry shadow (DexScreener txns) baru n=6. Ini fitur timing terbaik
   berikutnya tapi sumbernya mahal (rate limit).
2. **Coverage smart-money jelek**: 1.073 token pernah `fetch gagal` (7% baris
   log 30d) — dominan token `[SM]` (USEFUL 44×, SPACEXCOI 43×, PROP 42×...).
   Token smart-money yang justru paling menarik justru sering buta data.
3. **Exit-latency tidak terukur di jurnal**: tidak ada kolom waktu
   trigger→konfirmasi→fill. Digest D1 lama (*\/5 probe) sudah mati; probe file
   `shadow_latency_probe.jsonl` (28.440 baris) berhenti 08/11 (engine di-restart,
   probe out-of-process tidak auto-mulai lagi? — perlu dicek syarat start-nya).
4. **Kedalaman pasar (orderbook depth) hanya estimasi** `liq/4` (C4) — tidak
   ada pembacaan depth nyata per sisi. Untuk tier $10k di pool $50-100k,
   estimasi bisa meleset besar.
5. **Unit-mismatch quote-pool masih lolos ke NOTE** (41 SKIP) — data bars
   dalam satuan quote, bukan base (K29) — sudah ter-gate, tapi artinya 41
   kandidat kebuang karena data unit salah, bukan sinyal jelek.
6. **Token unlock/vesting/insider-cluster tidak ada** — K141/insider scans
   manual, tidak masuk keputusan otomatis.

### Yang SUDAH kuat (tidak perlu diisi)
- Verdict on-chain per entry (px_onchain/dev/kind/hash) — jarang ada bot
  paper sekelas ini yang punya bukti kontrak per keputusan.
- liq_ratio/holders history 11 titik per token, mcap snapshot entry+exit.
- Dataset audit: jurnal 34 kolom, 5 file jsonl shadow, state per token.

## B. INFRA — bolong kecil tapi nyata

1. **Konfirmasi 2-cycle TP/trail kena dampak perubahan cadence**: K30b dirancang
   saat cycle ±15 menit; sekarang cycle 60 menit (`time.sleep(3600)`) → TP/trail
   live bisa telat **sampai ~2 jam** utk konfirmasi kedua (SL bebas konfirmasi,
   interval 180s, aman). TRAIL_LIVE 30d net -$2.622 vs TRAIL bar +$527 — belum
   bisa dipisahkan kontribusi delay ini karena **data (A3) bolong**.
2. **Tidak ada rotasi log otomatis** — regime_live.log 8,2MB, journal 5,1MB;
   rotasi masih manual (satu file .20261004). Disk aman (707GB free), tapi
   kalau bot jalan berbulan-bulan, log 100MB+ memperlambat grep/diagnosa.
3. **Fetch-fail tanpa dead-letter**: 6.021 fetch gagal cuma di-log, tidak ada
   rekap per-token/source yang mudah ditindak (info di atas kuhitung manual).
4. **Probe exit-latency out-of-process tidak self-healing** — mati saat
   restart engine 08/11, tidak ada watchdog yang menyalakannya ulang.
5. **RegimeEngine Task Scheduler** = launcher one-time (next run 2099) — OK
   selama cmd `:loop` hidup, tapi tidak ada alert kalau cmd wrapper mati (hanya
   TgBotWatchdog utk tg_bot).

## C. Yang TIDAK bolong (dipastikan)

- FIFO pairing jurnal vs state: 0 posisi nyangkut; jurnal sehat (K22 reconcile).
- SL live 180s + on-chain verdict + gate 8 lapis + anti double-entry.
- Disk/venv/proses tunggal (psutil census) + watchdog tg-bot.

## Rekomendasi urutan (kalau mau isi celah)

1. **(infra, murah)** Kolom jurnal exit-latency: `trigger_ts`, `confirm_ts`,
   `fill_ts` (migration skema ekor, pattern K-Live) → ukur delay 2-cycle dulu,
   baru putuskan apakah TP/trail konfirmasi perlu cycle-time-aware.
2. **(infra, murah)** Log rotation harian + rekap fetch-fail per token di
   dashboard.
3. **(data, menengah)** Hidupkan lagi exit-latency probe dengan watchdog.
4. **(data, mahal)** Taker-split (bs) kalau rate-limit DexScreener kuat; jangan
   sebelum 1-3 selesai.
