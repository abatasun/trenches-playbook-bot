# Rancangan C — Lapisan On-Chain: decimals / Decimal / harga pool nyata / block pinning / rekonsiliasi

> **Untuk Hermes:** eksekusi bertahap (C1 → C5). Tidak ada perubahan logika trading tanpa lolos OOS split-waktu.
> Dokumen ini **rancangan**; belum ada kode produksi yang diubah. Semua bukti di bawah = hasil probe nyata 2026-10-10.

**Tujuan:** lane `src/regime/` berhenti mengandalkan **satu** sumber harga (API: DexScreener/GeckoTerminal/GMGN) untuk harga, impact, dan metadata token. Tambahkan **lapisan baca on-chain read-only, fail-closed**, aritmetika uang **exact** (Decimal/int, tanpa float), dan **rekonsiliasi per-block** — sekaligus jadi fondasi kalau nanti (keputusan terpisah) lane ini dieksekusi on-chain.

**Arsitektur ringkas:** 2 leg harga independen (API + on-chain `slot0`) → `dev_pct` → gate fail-closed; semua nominal lewat `money.py` (Decimal); setiap siklus baca **dipin ke satu block** (`block_number`+`block_hash`); kolom baru ditulis ke jurnal **mode shadow** dulu.

**Stack:** Python stdlib (`urllib`, `json`, `decimal`) + `pycryptodome` (keccak, **sudah ada**) — **tanpa** web3/eth-utils (tidak terpasang), tanpa private key, tanpa broadcast.

---

## 0. Status eksekusi
| Fase | Status | Bukti |
|---|---|---|
| C1 `money.py` | **SELESAI 2026-10-10** | `src/regime/money.py` + `tests/test_money.py` (18 tes); `pytest tests -q` → **554 passed, 2 skipped**; engine belum mengimpor modul ini (nol risiko) |
| C2 baca on-chain (`rpc.py`+`abi.py`+`token_meta.py`+`onchain_price.py`+CLI) | **SELESAI 2026-10-10 · SUDAH DI-COMMIT** (hash: `git log --oneline -1 --grep C1+C2`) | 4 modul + `tools/c_onchain_selftest.py`; **7 file tes baru**; `pytest tests -q` → **642 passed, 2 skipped** (+88); engine belum mengimpor (grep kosong = nol risiko) |
| C3 (shadow ke jurnal, aditif) | **KODE SELESAI 10/10** | belum aktif — **menunggu restart engine** (approval) |
| C4–C5 | belum | — |

Dua pitfall yang ketemu saat C1 (wajib diingat di C2+):
1. **`tick` Uniswap = FLOOR(log₁,₀₀₀₁ harga)** → dua jalur harga (sqrtPriceX96 vs tick) hanya bisa sepakat sampai **1 tick = 0,01 %**. Terukur di fixture: −0,0003 % … −0,0087 %. Ambang lebih ketat dari itu akan gagal palsu.
2. **`Decimal(2) ** 96` SALAH** (perpangkatan tunduk konteks prec=28 → 2⁹⁶ yang 29 digit dibulatkan, harga meleset ~1e-19). Wajib `Decimal(2 ** 96)` (konstruksi dari int = exact). Setelah diperbaiki: hitungan kita cocok dengan jawaban kontrak sampai **~1e-26 %**.

---

## 1. Bukti feasibility (probe nyata, 2026-10-10)

### 1.1 RPC 4663 dari host ini — 1 dari 5 hop hidup
| hop | endpoint | hasil |
|---|---|---|
| 0 | drpc | HTTP 403 |
| 1 | publicnode | HTTP 403 |
| 2 | blockreq | HTTP 403 |
| 3 | **pocket** | **OK, ~721 ms** |
| 4 | alchemy | HTTP 429 (kuota) |

- `eth_chainId` → `0x1237` = **4663** ✓
- `eth_blockNumber` → **84.595.043 → 84.598.851** (probe pertama → dump fixture)
- Sumber hop: `RPC_4663=<daftar, dipisah koma>` di `D:/unicrit-copy-farming-v5/unicrit-copy-farming-v5/.env` (**jangan cetak isinya**)
- **Implikasi:** jalur on-chain tidak boleh di tick-loop kritis; butuh health-cache per-hop + TTL + fail-closed. 4/5 hop mati = risiko operasional nyata (bukan teoretis).

### 1.2 Kontrak 4663 (dari `src/chain` repo unicrit, terverifikasi ada)
| Item | Alamat |
|---|---|
| v4 PoolManager | `0x8366a39cc670b4001a1121b8f6a443a643e40951` |
| v4 **StateView** | `0xf3334192d15450cdd385c8b70e03f9a6bd9e673b` |
| wrapped (WETH) | `0x0Bd7D308f8E1639FAb988df18A8011f41EAcAD73` |
| USDG | `0x5fc5360D0400a0Fd4f2af552ADD042D716F1d168` |

### 1.3 Harga on-chain **bisa** dibaca & **cocok** dengan API
`getSlot0(bytes32)` pada StateView (pool v4) dan `slot0()` pada pool v3 → `sqrtPriceX96` + `tick`.

Sanity ganda (dua metode independen, sesuai prinsip "jangan satu metode"):
- `tick=167731` → `1.0001^tick = 1,92e7`; `(sqrtPriceX96/2^96)^2 = 1,92e7` → **identik** ✓
- `tick=154196` → `1.0001^tick = 4,97e6`; jalur sqrt = `4,969e6` ✓

Perbandingan vs DexScreener (anchor ETH/USD dari DS = **$2.486,51**; quote pool = native ETH `0x0` atau WETH):

| token | tick | on-chain (USD) | DexScreener | dev |
|---|---|---|---|---|
| TATA | 167731 | 0,0001288 | 0,0001293 | **+0,34 %** |
| SWARM | 154196 | 0,0004104 | 0,0004086 | **+0,45 %** |
| BORRO | 154196* | 0,0005589 | 0,0005584 | **+0,10 %** |
| WOJAK | — | 0,0003523 | 0,0003512 | **+0,31 %** |
| CHOP | — | 0,0002416 | 0,0002411 | **+0,20 %** |

→ 5/5 pool sepakat **< 0,5 %**: ambang gate `dev > 2 %` = kalibrasi aman (tidak akan false-positive di kondisi normal, tapi menangkap harga stale/junk).

### 1.4 Fixture bukti (tersimpan)
- `logs/_probe_c_4663_20261010.json` (6 observasi)
- `tests/fixtures/onchain_4663_probe_20261010.json` (salinan untuk tes offline — **tidak butuh RPC**)

### 1.5 Keterbatasan sumber data yang WAJIB masuk desain
| # | Temuan | Dampak |
|---|---|---|
| a | `pool_address` di state bisa **bytes32 (poolId v4, 66 char)** atau **42 char (pool v3)** | resolver wajib dua cabang (`getSlot0` vs `slot0()`) |
| b | Jurnal menyimpan `token` **hanya prefix 16 char**, **tidak ada kolom pool** | join historis mustahil; C wajib **mencatat** token-42 + pool+kind **ke depan** |
| c | 900 prefix jurnal vs 750 state file → **157 prefix tanpa state** | baris lama tidak bisa di-resolve; jangan mengklaim cakupan 100 % |
| d | `symbol()` token = return **bytes32** non-standar (mis. `0x…0005`) | decode string wajib aman; `decimals` harus divalidasi `0<d≤36` + cross-check metadata |
| e | `getLiquidity(bytes32)` pada 2 pool berbeda → **2,9277e22 vs 2,9277e22** (beda 8e-9 relatif) | **JANGAN** pakai untuk impact sebelum tervalidasi lawan metode lain (Swap-event depth / getter PoolManager) |
| f | DexScreener tanpa header UA → **403**; rate-limit 429 | HTTP client wajib UA + backoff |
| g | Quote pool = **native ETH `0x0`** (bukan USDG/WETH) | konversi USD butuh **anchor ETH/USD** (pool WETH/USDG on-chain, fallback DS) |

---

## 2. Fase

| Fase | Isi | RPC? | Ubah logika trading? |
|---|---|---|---|
| **C1** | `money.py`: uang exact (Decimal/skala int) + harga dari sqrtPrice/tick | tidak | tidak (modul baru + tes) |
| **C2** | `rpc.py` + `token_meta.py` + `onchain_price.py` + CLI self-test | ya (read-only) | tidak |
| **C3** | Shadow: tulis `px_onchain`,`dev_pct`,`block_number` ke jurnal; gate K98 `dev>2 %` **shadow** | ya | **SELESAI (kode) 10/10** — 7 kolom aditif + `logs/regime_onchain_shadow.jsonl`; gate tetap **NOL**; aktif setelah restart |
| **C4** | Impact **EXIT** + `est_impact` sadar-decimals | ya | belum (shadow) |
| **C5** | Rekonsiliasi: `eth_call` quote/simulasi → bandingkan fill vs pool pada block+N | ya | belum |
| **C6** | (DITUNDA) eksekusi on-chain nyata — keputusan + key terpisah, di luar dokumen ini | — | — |

Aturan tetap: **paper**, tanpa kredensial, gate `distribution_blocked` **tidak disentuh**, restart engine **approval-gated**.

---

## 3. Tugas bite-sized (TDD)

### Task 1 — `money.py`: quantize + skala unit
- Create: `src/regime/money.py`, `tests/test_money.py`
- Langkah: tulis tes gagal → `D("0.1")` , `to_units(Decimal("0.1"), 18) == 100000000000000000`, `from_units(...,18) == Decimal("0.1")`, tolak `decimals` di luar 0..36.
- Verifikasi: `python -m pytest tests/test_money.py -q` → PASS.

### Task 2 — `sqrt_price_to_price()` (dua jalur harus sepakat)
- Create: tambah ke `money.py`; Test: `tests/test_money.py`
- Tes: dari fixture (`tick=144952`, `sqrtPriceX96` pada JSON): `px_from_tick(tick)` vs `sqrt_price_to_price(sqrtPriceX96, dec0, dec1)` → dev relatif `< 1e-9`.
- Verifikasi: `python -m pytest tests/test_money.py -q`.

### Task 3 — `dev_pct()` + gate fail-closed
- Create: `money.py` (`dev_pct(a,b)`), `tests/test_money.py`
- Tes: `dev_pct(None, x) is None` → dipanggil gate = **REJECT** (fail-closed), bukan "lolos".

### Task 4 — `rpc.py`: hop + health-cache + chain guard
- Create: `src/regime/rpc.py`, `tests/test_rpc_hops.py` (mock transport: **tanpa jaringan**)
- Tes: hop-0 gagal → jatuh ke hop-1; semua gagal → exception bertipe jelas; `chainId != 4663` → exception; **URL tidak pernah muncul** di pesan log (uji string).
- Verifikasi: `python -m pytest tests/test_rpc_hops.py -q`.

### Task 5 — Block pinning
- Create: `rpc.py` (`block_pin()` → `{number, hash, ts}`), `tests/test_block_pin.py`
- Tes: dua read dalam satu siklus memakai `blockTag` yang sama; mismatch → fail-closed.

### Task 6 — `token_meta.py`: decimals + validasi
- Create: `src/regime/token_meta.py`, `tests/test_token_meta.py`
- Tes: `decimals=18` dari fixture; `decimals` di luar 0..36 → tolak; symbol bytes32 (`0x…0005`) → decode aman; cache tulis ke `logs/regime_token_meta.json` (fixture dir, bukan `logs/` asli).

### Task 7 — `onchain_price.py`: resolver pool + harga + dev
- Create: `src/regime/onchain_price.py`, `tests/test_onchain_price.py`
- Tes (fixture, offline): pool 66 char → `getSlot0`; pool 42 char → `slot0()`; quote `0x0` → pakai anchor ETH/USD; hasil = angka pada tabel §1.3 ± toleransi; `dev_pct` dihitung; TTL 15 s (cache).
- Verifikasi: `python -m pytest tests/test_onchain_price.py -q`.

### Task 8 — CLI self-test (live, read-only, rate-limited)
- Create: `tools/c_onchain_selftest.py`
- Perintah: `python tools/c_onchain_selftest.py --n 6` → tabel `token, pool, kind, tick, px_onchain, px_ds, dev%`.
- Verifikasi: jalankan 1×; simpan keluaran sebagai bukti.

### Task 9 — Shadow ke jurnal (C3)
- Modify: `src/regime/engine.py` (tulis kolom baru), konsumen jurnal (`tools/pnl_net.py`, `tools/journal_validator.py`, `tools/journal_suspects.py`) wajib **tahan kolom baru** (K80 sidecar).
- Tes: `python -m pytest tests/test_pnl_net.py tests/test_k80_journal_validator.py tests/test_journal_suspects_sidecar.py -q`.
- Kumpulkan **n ≥ 200** baris shadow → evaluasi OOS split-waktu **sebelum** enforce.

### Task 10 — Impact EXIT + decimals-aware (C4)
- Modify: `est_impact` (entry + **exit**), pakai kedalaman pool tervalidasi (bukan `getLiquidity` sebelum tervalidasi).
- Tes: unit + OOS replay seperti R1 (`tools/entry_cost_ab_replay.py`, `tools/ec_oos_split.py`).

---

## 4. File yang kemungkinan berubah
| File | Aksi |
|---|---|
| `src/regime/money.py` | **baru** |
| `src/regime/rpc.py` | **baru** |
| `src/regime/token_meta.py` | **baru** |
| `src/regime/onchain_price.py` | **baru** |
| `tools/c_onchain_selftest.py` | **baru** |
| `tests/test_money.py`, `test_rpc_hops.py`, `test_block_pin.py`, `test_token_meta.py`, `test_onchain_price.py` | **baru** |
| `src/regime/engine.py` | shadow: 3 kolom jurnal (C3), impact exit (C4) |
| `tools/pnl_net.py`, `tools/journal_validator.py`, `tools/journal_suspects.py` | konsumen jurnal: tahan kolom baru |
| `logs/regime_token_meta.json` | cache runtime (baru) |

## 5. Validasi
```bash
python -m pytest tests/test_money.py tests/test_rpc_hops.py tests/test_block_pin.py tests/test_token_meta.py tests/test_onchain_price.py -q
python -m pytest tests -q                      # suite penuh (baseline 536 passed / 2 skipped)
python tools/c_onchain_selftest.py --n 6       # live read-only
python tools/pnl_net.py && python tools/journal_validator.py
```

## 6. Risiko & tradeoff
1. **RPC rapuh (1/5 hop).** Mitigasi: health-cache + TTL + retry, hanya dipanggil saat ENTRY/EXIT, **bukan** per-tick. Kalau gagal → **fail-closed (SKIP)**, bukan asumsi harga API saja.
2. **Kuota/latensi.** 721 ms/hop → anggaran siklus naik. Mitigasi: cache 15 s, batching (Multicall3) bila perlu.
3. **Lens RH fork** (`getLiquidity` anomali) → sumber likuiditas harus divalidasi silang sebelum dipakai untuk impact.
4. **157 prefix jurnal tanpa state** → cakupan historis tidak 100 %; jangan janjikan backfill.
5. **Kolom jurnal baru** bisa merusak konsumen (K80/Σ) → wajib tes konsumen sebelum tulis.
6. **Tambahan biaya**: kalau hop existing makin mati, perlu RPC berbayar khusus 4663 (keputusan user).

## 7. Pertanyaan terbuka (butuh keputusan user)
1. **Cakupan sekarang** — C1+C2 saja (offline + pembaca read-only, nol risiko trading), atau langsung C1–C3 (tulis kolom shadow ke jurnal)?
   *Rekomendasi: C1+C2 dulu* — keyakinan **~80/20** bahwa ini jalur paling aman & tetap membuka C3 nanti.
2. **Ambang gate dev%** — 2,0 % (5/5 pool terukur < 0,5 %)?
   *Rekomendasi: ya, 2,0 %, mode shadow 200 sampel.* Keyakinan **~75/25**.
3. **Kolom jurnal baru** (`px_onchain`, `dev_pct`, `block_number`) — **ok**? (dibutuhkan untuk audit & OOS)
   *Rekomendasi: ok, additive, sidecar-friendly.*
4. **Anchor ETH/USD** — on-chain (pool WETH/USDG) **+ fallback** DS, atau DS saja?
   *Rekomendasi: on-chain dulu, fallback DS dicatat sebagai `anchor_src`.*
5. **RPC**: bertahan di hop existing vs langganan RPC 4663 sendiri?
   *Rekomendasi: bertahan + health-cache, evaluasi 7 hari.*

---

## 8. Yang TIDAK dilakukan (batas tegas)
- Tidak ada penandatanganan transaksi / private key / broadcast.
- Tidak mengubah gate `distribution_blocked`, trail 15 %, K50.
- Tidak mengubah keputusan ENTRY/EXIT sebelum ada bukti OOS.
- Tidak memodifikasi `logs/regime_state/*.json` (read-only).

---

## 9. LOG EKSEKUSI C4 & C5 (2026-10-10, selesai)

**C4 — impact ENTRY+EXIT + kedalaman tervalidasi**
- Modul baru: `src/regime/impact.py` (27 tes), `src/regime/pool_depth.py` (19 tes);
  `tools/c4_depth_live.py` (bukti live M1 vs M2) → `logs/c4_depth_proof_20261010_1308.json`.
- Wiring: `shadow_onchain.py` + `depth_reader` opsional (aditif JSONL), flag
  `shadow_depth_enabled` default **False** (config), `tests/test_shadow_onchain.py` +7 tes.
- Bukti: v4 `getLiquidity` = 2,9277e22 utk 4 pool berbeda → **tidak sah**; v3 `liquidity()`
  tak konsisten dgn slot0 (L nyata ≈ 2,7e16 vs 1,43e18) → sumber rantai sah = **replay log Swap**;
  rasio `m2/(ds/4)` = 0,5028·0,5059·0,5068 (stabil) ⇒ depth_m2 ≈ ds_liq/8.
- Impact terukur vs gate (skala $1k): 0xd8a01cde 1,372 % vs gate 0,94 % (2,1×);
  0x7d6436da 2,363 % vs 2,27 %; 0x34d0dc12 0,0054 % vs 0,40 % (gate konservatif).
  ⇒ cap K33 **TIDAK** diubah (wajib OOS split-waktu).

**C5 — rekonsiliasi harga**
- `src/regime/recon.py` (16 tes) + `tools/c5_recon.py` → `logs/c5_recon_20261010_1312.json`.
- REPRO: 8/8 sampel C3 dibaca ulang pada block tercatat = **IDENTIK (dev 0,000000 %)** ⇒
  `eth_call` historis (≥3.000 blok mundur) tersedia; "block+N" layak.
- FILL: 1 baris jurnal → dev +1,0674 % > HARD 1,0 % ⇒ SUSPECT, jalur N±300 OK ⇒
  konsisten dgn verdict `FAIL` jurnal. Temuan: kolom `token` jurnal terpotong 16 char
  ⇒ alat pakai prefiks + guard ambiguitas (opsi permanen: kolom `onchain_pool`, skema 30→31).

**Suite:** `741 passed, 2 skipped` (dari 672) — nol regresi. Engine lama tetap jalan (pid 11464,
09:58:52); **belum restart** (C4 flag mati ⇒ nol perubahan perilaku).

