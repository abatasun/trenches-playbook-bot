# K164 (11/11) — Rotasi log otomatis (isi celah K162 #2)

## Apa
`regime_live.py` `_Tee` kini punya rotasi size-based: log > 20 MB → rename ke
`.1`/`.2`/`.3` (simpan 3 generasi), file baru dibuka. Cek murah (tiap 300
tulisan), fail-open (rotasi gagal = lanjut tulis file lama).

## Bukti
- Smoke test sandbox: 2000 tulisan dgn threshold 2.000 B → `test.log`,
  `test.log.1`, `test.log.2`, `test.log.3` terbentuk ✓.
- Backup: `regime_live.py.bak_k164_20261111_0155`.
- Engine di-restart 01:55 (23912→13852) → kode rotasi aktif. Log 8,2 MB akan
  ter-rotate saat menyentuh 20 MB (±2-3 bulan pada ritme sekarang).

## SM coverage (celah K162 #1) — akar masalah ketemu, belum dipatch

Rantai kejadian token [SM] (USEFUL 44x, SPACEXCOI 43x, ...):
1. K28 menemukan net-buy smart-money → add token ke universe (in-memory)
2. Pool token itu BARU dibuat hari itu → **belum terindeks GeckoTerminal** →
   `fetch_token_state` gagal (metadata pool 404)
3. K46c: 3x gagal berurutan → pruned dari universe
4. K28 cycle berikutnya menemukan net-buy yang sama → add lagi → kembali ke 2
   → **siklus add-prune-add tanpa akhir** (44x = 44 episode gagal, bukan 44
   cycle berturut)

**Solusi kandidat (butuh replay/validasi, tidak dipatch malam ini):**
- a) Delay grace-period: token hasil K28 jangan di-fetch sebelum pool berumur
  >10 menit (cek pool_created_ts dulu) — murah, tapil perlu cek Gecko mengindeks
  berapa cepat.
- b) Naikkan ambang K46c khusus token [SM] baru (3x → 6x) — paling murah tapi
  memperpanjang siklus bodoh.
- c) Fallback fetch ke DexScreener dulu utk pool baru (data sudah ada di ds) —
  paling benar, kerja sedikit lebih banyak.
Rekomendasi: (c), shadow-kan hasil fetch ds vs gecko dulu (log-only) → lalu
promosi. Belum dieksekusi — butuh sesi terpisah dgn persetujuan operator.


## UPDATE 02:24 — K166 IMPLEMENTED (bukan lagi kandidat)

Akar masalah ketemu saat eksekusi: **K28 menambah token [SM] dengan
`pool = alamat TOKEN itu sendiri`** — bukan alamat pool. Gecko pool lookup 404
pasti → fetch gagal → K46c prune (3x) → K28 add lagi → siklus 30-44x tanpa
akhir. (Uji langsung: ds /tokens/CASHCAT mengembalikan pair ASLI 0xA70f... dgn
liq $1,38jt — terbukti data ds cukup utk resolve.)

### Fix
- Helper `_resolve_pool_for_token(token, network)` — ds /tokens/{addr}, pilih
  pair liquidity terbesar, liq>0 wajib; None = belum terindeks.
- Call-site K28: resolve SEBELUM add; None → skip cycle ini SAJA (token tidak
  masuk `_discovered` → K28 menemukan lagi → resolve dicoba ulang; tidak
  di-prune bodoh). Log cycle kini `lulus filter (added N, unresolved M)`.
- Live check: CASHCAT → pair dikenal ✓. Test `test_k166_sm_pool_resolve.py`
  (4: pilih-terbesar, liq-0=None, 404=None, live) ✓. Suite **1181 pass**.
- Backup `engine.py.bak_k166_20261111_0223`; engine restart 02:24
  (1620→17836).

### Efek yang diharapkan
- Token [SM] baru masuk universe dgn pool asli → metadata & bars ter-fetch →
  K28 flow benar-benar jadi sinyal (bukan radar buta).
- Siklus add-prune-add hilang → log lebih bersih, kuota ds/gecko hemat.
- Rollback: `engine.py.bak_k166_20261111_0223` + restart.
