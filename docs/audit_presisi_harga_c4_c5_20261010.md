# Audit Presisi Harga — C4 & C5 (2026-10-10)

Lanjutan utas C1→C5 pada `trenches-playbook-bot` (paper, $1.000/posisi, Robinhood Chain 4663).
C1 (Decimal/`_Q96`), C2 (harga on-chain + orientasi quote), C3 (sampler shadow) sudah selesai.
**Nol perubahan gate**: `distribution_blocked`, K33 `max_impact_pct=1.1`, trail 15%, K50 (cut 12%)
tidak disentuh. Tidak ada eksekusi/broadcast; semua pembacaan read-only.

---

## C4 — Impact ENTRY+EXIT & kedalaman pool yang DIVALIDASI

### C4.1 Temuan: dua sumber kedalaman rantai TERBUKTI tidak sah

Diuji live (block 84.777.159, 5 hop, pin deterministik):

| Metode | Hasil | Bukti |
|---|---|---|
| v4 `getLiquidity(poolId)` (StateView) | **2,9277e22 untuk 4 pool BERBEDA** (beda relatif ~1e-9) | nilai konstan → tak mungkin kedalaman nyata |
| v3 `liquidity()` | 1,43e18 dengan `slot0` yang konsisten (tick −217673 ⟺ P_raw 3,52e-10) tetapi **L tidak konsisten** dengan reserve hasil hitung (L nyata ≈ 2,7e16) | `liquidity()` bukan L standar di fork ini |
| **Replay log `Swap` (M2)** | rasio `depth_m2 / (ds_liq/4)` = 0,5028 · 0,5059 · 0,5068 | **stabil 3 pool** → layak dipakai, beda definisi konstan |

→ Sesuai catatan C2: **`getLiquidity` jangan dipakai**. Sumber rantai yang sah = replay log `Swap`.

### C4.2 Bukti impact nyata vs estimasi gate (skala $1.000, band $300–$3.000)

| pool | kind | log 50k-blk | titik | impact TERUKUR | depth_m2 | ds_liq | gate% (yang JALAN) | verdict |
|---|---|---|---|---|---|---|---|---|
| 0xd8a01cde… | v3 | 430 | 80 | **1,372 %** | 1,974e4 | 1,558e5 | 0,94 | **OBS-DIATAS-GATE (≈2,1×)** |
| 0x7d6436da… | v4 | 34 | 2 | **2,363 %** | 6,435e3 | 5,088e4 | 2,27 | **OBS-DIATAS-GATE (≈1,2×)** |
| 0x34d0dc12… | v3 | 40 | 11 | 0,0054 % | 6,707e6 | 1,015e6 | 0,40 | SELISIH (gate justru konservatif ≈20×) |
| 6 pool lain | v3/v4 | 1–9 | 0 | — | — | — | — | fail-closed (tak terukur) |

Bacaan jujur: pada 2 pool dengan sampel terukur, **impact nyata ≥ estimasi gate** (0,94 %→1,37 % dan
2,27 %→2,36 %); pada 1 pool justru jauh lebih tipis dari dugaan. Karena itu **cap TIDAK diubah** —
sesuai aturan user: perubahan gate wajib lewat uji OOS split-waktu (pola R1:
`tools/entry_cost_ab_replay.py`, `tools/ec_oos_split.py`).

### C4.3 Kode

| Berkas | Isi | Tes |
|---|---|---|
| `src/regime/impact.py` | impact/cost Decimal (`legs=2` = semantik R1 lama), dekode `Swap` v3/v4 (topik berbeda), `points_from_swaps` (+filter arah), `implied_depths`, `observed_impact_pct`, `depth_verdict`, `impact_verdict` | 27 |
| `src/regime/pool_depth.py` | `fetch_swap_logs` (v3: pool; v4: PoolManager `0x8366a39c…951` + topic1=poolId; turunkan span 50k→10k), `swap_notionals`, `swap_directions`, `depth_from_logs`, `depth_report` (M1 vs M2, dev>50% = tak tervalidasi) | 19 |
| `src/regime/shadow_onchain.py` | `depth_reader` opsional → field aditif di **JSONL** (`depth_m2_usd`, `impact_entry_pct`, `impact_exit_pct`, `obs_impact_med_pct`, `depth_n_logs`, …). Gagal ⇒ `depth_err`, lane tak terganggu | +7 |
| `src/regime/config.py` | `shadow_depth_enabled: bool = False` (default mati ⇒ nol perubahan perilaku) | — |
| `tools/c4_depth_live.py` | bukti live M1 vs M2 (tabel + `logs/c4_depth_proof_*.json`) | — |

Semua numerik `Decimal` (`money.py`, `_PREC=60`, `tick`=FLOOR); nol float untuk uang.
Dekode/impact independen dari kuantitas API ⇒ tidak "satu metode kalkulasi".

---

## C5 — Rekonsiliasi harga (fill vs pool, block N dan N±Δ)

`src/regime/recon.py` (16 tes) + `tools/c5_recon.py` (bukti live, `logs/c5_recon_*.json`):

1. **REPRO sampler** — sampel C3 dibaca ulang `eth_call` pada `block` yang tercatat:
   **8/8 IDENTIK, dev −0,000000 %** (block 84.766.959 … 84.769.989 → hop hidup melayani
   state historis ≥ 3.000 blok; `eth_call` mundur terbukti bisa dipakai untuk "block+N").
2. **FILL vs pool** — baris jurnal ber-`onchain_block`:
   `fill 0,00253254` vs `pool 0,002505794` → **dev +1,0674 % > HARD 1,0 % ⇒ SUSPECT**,
   `clamp_px` = harga pool; **jalur harga N−300..N+300 = 0,00250579..0,00255411 ⇒ OK**
   (fill masih di dalam jalur). Verdict jurnal untuk baris ini memang `FAIL` ⇒ **konsisten silang**.
3. **Guard A** (fill > 3× median `px_hist` ⇒ SUSPECT + clamp median) ikut diuji di `recon.fill_verdict`.

### Temuan C5
- **Kolom `token` jurnal TERPOTONG 16 char** (warisan C2) ⇒ join alamat→pool mustahil.
  Alat memakai pencocokan prefiks 8 byte + guard ambiguitas (prefiks ganda dibuang).
  Opsi permanen (butuh keputusan): simpan alamat penuh / kolom `onchain_pool` (skema 30→31).
- Baru **1** baris jurnal punya data on-chain (engine C3 baru aktif 09:58; pasar sepi) ⇒
  rekonsiliasi otomatis belum punya tenaga statistik. Alat siap; data akan menumpuk sendiri.

---

## Batas & langkah berikutnya

- Gate/strategi: **tidak ada** yang diubah. C4 di shadow (flag mati) → jalan hanya setelah restart + flag.
- Belum ada eksekusi nyata (C6 di luar lingkup); nol key/secret/broadcast.
- Langkah OOS (menunggu n>~60 sampel + trade tutup): hitung ulang cap K33 dengan
  `depth_m2` sebagai pembanding impact (`tools/entry_cost_ab_replay.py` + `ec_oos_split.py`),
  split waktu in-sample/OOS, baru ajukan nilai cap.

## Perintah verifikasi

```bash
D:/bots/eth-usdc-base-bot/.venv/Scripts/python.exe -X utf8 -m pytest -q            # 741 passed, 2 skipped
D:/bots/eth-usdc-base-bot/.venv/Scripts/python.exe -X utf8 tools/c4_depth_live.py   # M1 vs M2
D:/bots/eth-usdc-base-bot/.venv/Scripts/python.exe -X utf8 tools/c5_recon.py 8      # REPRO + FILL
```

## Aktivasi live (10/10, restart 13:41 dan 13:49)

- Flag `shadow_depth_enabled = True` (config.py). Jurnal 30 -> **31 kolom**, kolom baru
  `onchain_pool` (nilai PENUH, tidak dipotong) di ujung header; migrasi aditif, idempoten.
- Guard budget: depth (1 `eth_getLogs` ekstra) di-skip bila jatah siklus sudah terpakai
  >40 persen (`depth_budget_frac`); biaya terukur dimasukkan ke `_spent[cycle]`.
- Bukti live dari jsonl engine (13 percobaan depth): **2 terukur** (contoh
  `depth_m2_usd = 2291,32`), 3 "v4/other tak memadai" (poolId 32 byte), 3 "tak ada titik
  swap terukur", 3 "budget", 2 "NoHopAvailable" (kuota hop per-IP). **0 crash** — semua
  fail-open dengan alasan eksplisit.
- Suite: **745 passed, 2 skipped**.

## Lanjutan: depth sisi-BASE utk pool ber-quote non-USDG/ETH

Alasan: `depth_plan` dulu menolak `quote_kind=other` (3/13 percobaan live sia-sia).
Kunci: M1/M2 dari log Swap pakai **rasio sqrtPriceX96** -> impact% bebas desimal;
yang perlu cuma SATU faktor skala USD. Jadi sisi BASE bisa dipakai.

- `pool_depth.depth_side_plan()` (fungsi MURNI): usdg -> sisi quote; eth -> sisi quote+anchor;
  other -> sisi base dengan skala `px_onchain` (independen) atau `px_api` (ditandai).
- `swap_notionals/depth_from_logs(side="base")`; record kini bawa `dec_base`, `dec_quote`,
  `base_is_c0_chain`; keluaran depth menambah `depth_side`, `depth_skala_usd`,
  `depth_usd_independen`, `depth_verdict`.
- Jatah depth TERPISAH (`shadow_depth_budget_s`=20 s/siklus, `depth_budget_s`) supaya
  jatah baca harga C3 (30 s/siklus) tidak termakan; biaya depth tak masuk `_spent`.
- Bukti: 752 passed / 2 skipped; live `depth_m2_usd=10908,88` (quote-eth); probe
  `tools/c4_base_probe.py` -> plan `side=base, src=px_api(pendekatan), dec=18`;
  engine: pool v4/`other` menembus fetch (err lanjut = "tak ada titik swap terukur",
  bukan galat fetch). Kuota RPC per-IP tetap jadi pembatas probe luar.
