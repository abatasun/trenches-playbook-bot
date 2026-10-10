# Rancangan Audit — Presisi Harga, PnL, Entry/SL/TP/Trailing

> **Lane yang diaudit:** `src/regime/` (`trenches-playbook-bot`, paper, $1.000/posisi).
> **Tanggal rancangan:** 2026-10-10 · **Sifat:** read-only + aditif (tidak mengubah engine/config).
> **Harness eksekusi:** `tools/audit_presisi_static.py` (statis, bisa dijalankan ulang).

---

## 0. Tujuan & pertanyaan audit

Menjawab satu pertanyaan: **apakah lane `regime` sudah memakai konsep "harga on-chain +
integer arithmetic + validasi harga independen + simulasi transaksi + rekonsiliasi receipt"?**

Keluaran berupa verdict per item (**PASS / PARTIAL / FAIL / N/A**) + bukti (path:line, tes, angka),
bukan opini. Semua klaim harus punya satu bukti yang bisa direproduksi.

---

## 1. Arsitektur ideal (acuan) vs realita lane `regime`

| Lapisan | Ideal (acuan) | Realita `src/regime/` |
|---|---|---|
| A. Price & pool data | RPC pool state (`slot0`/`sqrtPriceX96`/reserves) + `block number` + decimals | **API pihak ketiga**: GeckoTerminal pool OHLCV (`_oh_gecko`), fallback DexScreener (`_dexscreener_snapshot`), GMGN kline. Tidak ada RPC, tidak ada `block number` |
| B. Precision engine | `Decimal`/BigInt + skala eksplisit + aturan pembulatan | **`float` murni** (JSON API → `float()`), 0 `Decimal`, 0 `Fraction`, 13 `round()` |
| C. Risk & execution validator | Quote → slippage → `minOut` → saldo → simulasi tx | **Gate heuristik berbasis band**: K9 (bar basi), K33 (`est_impact` ≤1,1%), K96 (skala harga), `distribution_blocked`, `RISK_MAX_OPEN`. Tidak ada quote/simulasi tx |
| D. Receipt reconciliation | Decode event swap, fill aktual, gas, saldo | **Tidak ada** (paper): PnL = `capital_usd × outcome_pct` — mark-to-market, bukan fill |
| E. Fail-closed | Harga stale / RPC beda block / pool berubah → **tidak entry** | **Kuat**: default semua gate = SKIP/tahan (K9, K33, K96, K92b, B2, SUSPECT) |

**Kesimpulan arah:** kekuatan lane ini ada di **E (fail-closed) + validasi identitas/unit (A/C)**;
kelemahan sistematis ada di **B (presisi) dan D (rekonsiliasi)** — konsekuensi wajar dari bot paper
yang sumbernya API, bukan RPC.

---

## 2. Lima tahap audit

### Tahap 1 — Peta aliran harga (wajib, jangan dilewati)
Lacak satu harga dari sumber → bar → entry px → exit px → kolom `usd` jurnal.
Output: diagram `sumber → fungsi → field → konsumen`.
Titik yang harus dinamai eksplisit:
`fetch_token_state()` → `_oh_gecko()` → `px_hist`/`_last_bar` → `_k92b_exit_px()` → `ev.outcome_pct`
→ `ev.usd = cfg.capital_usd * ev.outcome_pct / 100`.

### Tahap 2 — Static check (otomatis, `tools/audit_presisi_static.py`)
Grep terstruktur atas `src/`: `decimals`, `Decimal`, `Fraction`, `float(`, `round(`, `slippage`,
`minOut`, `receipt`, `web3`, `block_number`, simbol gate.
Output: tabel verdict + `--json` untuk dipakai tes/cron.

### Tahap 3 — Replay deterministik (envelope exit)
`tools/entry_cost_ab_replay.py` (freeze `logs/_replay_freeze_ec_20261010.json`) — A/B arm dengan
fill `bar.close` + latensi 1 bar. Aturan: **pakai arah/Δ, bukan dolar** (envelope replay pesimis:
Σ arm A −$10.224 vs jurnal aktual −$2.321).

### Tahap 4 — Forensik jurnal (sumber kebenaran = `logs/regime_journal.csv`, BOM → `utf-8-sig`)
Alat: `tools/journal_validator.py`, `tools/journal_suspects.py`, `tools/audit_usd_basis.py`,
`tools/journal_sidecar.py` (baris CORRECTION wajib dihormati → `usd_real(corr, ts, token, usd)`).
Target temuan: unit junk (kelas K92b/B2/K96/MARIO), PnL phantom, `CLOSE` tanpa addr → simbol duplikat.

### Tahap 5 — Uji unit/integration guard harga
`tests/`: `test_k92b_live_px_sanity`, `test_k71e_unit_sanity`, `test_k95_ident_guard`,
`test_regime_v2_k29_unit_consistency`, `test_regime_v2_k43_unit_sanity`, `test_regime_v2_k96_token_px_gate`,
`test_k91_k92_quality_gates`, `test_k33_impact_config`. Baseline suite: **525 passed / 2 skipped**
(<525 = regresi nyata).

---

## 3. Checklist audit (9 item inti + 3 risiko memecoin)

| # | Item | Kriteria PASS | Cara uji |
|---|---|---|---|
| 1 | Token decimals | Semua nilai mentah token dikonversi dgn decimals benar | grep `decimals` + uji konversi |
| 2 | Harga & arah pair | Tidak tertukar token0/token1, base/quote diverifikasi | K20/K24/K29/K43/K96 + tes |
| 3 | Integer & rounding | Tidak ada `float` untuk nilai mentah/uang; pembulatan eksplisit | grep `Decimal`/`Fraction`/`float(` |
| 4 | Slippage & `minOut` | `minOut` ditetapkan sebelum tx | grep `slippage`/`minOut` di jalur |
| 5 | PnL & biaya | Gas + fee DEX + slippage masuk PnL | grep `CostModel`/`fee_bps` di jalur |
| 6 | Harga jual realistis | PnL pakai estimasi hasil swap yang dapat dieksekusi | ada cek impact/kedalaman pool |
| 7 | Receipt reconciliation | Saldo & fill aktual dicocokkan pasca-tx | grep `receipt`/decode event |
| 8 | Unit & integration tests | Kasus harga ekstrem, decimals beda, tx gagal, pembulatan | jumlah + hasil tes |
| 9 | RPC & block consistency | Data punya `block number`; reorg ditangani | grep `block_number`/`block_hash` |
| M1 | Trailing pakai harga benar | Harga peak = harga yang **bisa** dijual, bukan candle | K13b + `_exit_unit_net` + trail |
| M2 | PnL bukan sekadar mark-to-market | Dampak penjualan ke pool diperhitungkan | K33 (`est_impact`) + exit impact |
| M3 | Migrasi pool ditangani | Pool/token baru → harga/alamat/liq lama tidak dipakai | flag `migrated` + ident guard |

Verdict: **PASS** (mekanisme ada + dipakai + bukti), **PARTIAL** (ada tapi tak lengkap/tak dipakai di
jalur yang diaudit), **FAIL** (tidak ada), **N/A** (di luar cakupan bot paper).

---

## 4. Format laporan akhir

```
AUDIT PRESISI — lane regime · <tanggal>
Skor: PASS n / PARTIAL n / FAIL n / N/A n
| # | Item | Verdict | Bukti (path:line / tes / angka) | Dampak | Rekomendasi (reversible) |
```
Aturan pelaporan:
- Setiap verdict **wajib** satu bukti mentah (path:line, nama tes, atau angka jurnal).
- Angka PnL sah hanya dari `logs/regime_journal.csv` (sidecar-aware); alat cepat bisa kena
  artefak K96 `0x385f4f` (Okt +$235.110 palsu) — jangan pakai sebagai dasar verdict.
- Tidak menyarankan perubahan gate distribusi tanpa uji **OOS split-waktu** lebih dulu.

## 5. Definition of done

1. Harness `tools/audit_presisi_static.py` jalan & exit 0.
2. Tabel verdict 12 item terisi dengan bukti (bukan "sepertinya").
3. Temuan FAIL dipetakan ke perubahan **reversible** + urutan: static → replay → OOS → deploy.
4. Baseline suite tetap ≥525 passed / 2 skipped.

## 6. Lubang yang sudah diketahui (jangan diklaim aman)

- **B (presisi):** seluruh jalur uang = `float`; 0 `Decimal`. Aman **hanya** karena tidak ada
  satuan token mentah yang disentuh.
- **D (rekonsiliasi):** tidak ada fill aktual → PnL bruto (round-trip ≈3,15% ≈ $31/pos tidak
  dikurangkan di jurnal regime; CostModel utuh hanya di `src/trenches/paper.py`).
- **9 (block):** tanpa `block number` tidak ada konsep "RPC beda saat block sama" / reorg.
- **M3:** fallback DexScreener tidak mengisi `pool_created_ts` → `age_s()=None` → regime D
  (migrated) & A_EARLY bisa mati (terdokumentasi di `engine.py:1343-1346`, K93).

---

## 7. Hasil baseline 2026-10-10 (tahap 2 + sebagian tahap 5)

Perintah: `python tools/audit_presisi_static.py` · suite: `python -m pytest tests -q`

```
[FAIL   ] 1 Token decimals            grep 'decimals' di src/ = 0 hit
[PASS   ] 2 Harga & arah pair         guard _rel_base_addr/_rel_quote_addr/_unit_mismatch/_ghost/K96 lengkap; tes 4/4
[FAIL   ] 3 Integer & rounding        Decimal=0 Fraction=0 | engine float(=50 round(=15
[PARTIAL] 4 Slippage & minOut         jalur regime=0 | fleet=7 (src/trenches/paper.py CostModel)
[FAIL   ] 5 PnL & biaya               engine CostModel=0, rumus bruto capital×outcome_pct=True
[PARTIAL] 6 Harga jual realistis      est_impact/max_impact_pct=8 hit (ENTRY saja, belum EXIT)
[FAIL   ] 7 Receipt reconciliation    jalur regime=0
[PASS   ] 8 Unit & integration tests  75 file tes; 13 tes guard harga/unit
[PARTIAL] 9 RPC & block consistency   block_number di src/=3 (follower/logwatcher.py); regime=0
[PASS   ] 10 Fail-closed (gate)       gate hadir 9/9
[PARTIAL] M1 Trailing harga benar     K13b + d_trail_pct + label fill; peak masih dari harga pool/candle
[PARTIAL] M2 PnL bukan mark-to-market cek impact MASUK ada (K33), KELUAR belum
[PARTIAL] M3 Migrasi pool             migrated + pool_created_ts ada; fallback DexScreener kosong (K93)
SKOR: PASS=3 · PARTIAL=6 · FAIL=4
```

Suite: **525 passed / 2 skipped in 76,49 s** (baseline utuh — tidak ada regresi).

**Pembacaan hasil:** kekuatan lane = **fail-closed (10) + validasi identitas/unit (2) + jaring tes (8)**.
Kelemahan = **presisi (1,3), biaya (5), rekonsiliasi (7), block pinning (9)** — semuanya
konsekuensi bot paper berbasis API. Item 5 adalah satu-satunya yang berdampak **sekarang**
(PnL jurnal bruto → angka dilaporkan terlalu optimistis ≈$31/posisi); sisanya berdampak **saat
pindah ke eksekusi on-chain**.

---

## 8. Tahap 4 — forensik jurnal (dijalankan 2026-10-10 07:30–07:45, read-only)

Perintah & keluaran nyata:

```
python tools/journal_validator.py   -> rows=18623 sells=460 outlier_skip=1
                                       contract_violations=0 sidecar_corrected=6
                                       n=459 WR=31.8% PF=0.92 PnL=$-5666 (as-written $-10665)
python tools/audit_usd_basis.py     -> 439 SELL (|pct|>1%) | pelanggaran kontrak: 0
python tools/repair_usd_basis.py    -> 0 / 18621 baris perlu dikoreksi (idempoten)
python tools/journal_suspects.py    -> SELL 461 | Sigma as-written +224,488.95
                                       BERSIH (tanpa flag) as-written -15,710.37
```

**Neraca phantom (semua sudah dikoreksi sidecar):**

| baris | as-written | usd_real | sebab |
|---|---|---|---|
| `0x385f4f` ts 1791525401 | +235.154,19 | 0,00 | K92b2 live-px junk 236× |
| 5 baris unit-mismatch | −999,80 / −999,60 / −1.000 ×3 | 0,00 | unit junk (K54c) |
| **Σ koreksi** | **+230.154,79** | | |

**3 bug alat audit ditemukan & diperbaiki (standing order: fix + bukti):**

1. `tools/journal_suspects.py` menjumlahkan `usd` **as-written** → melanggar aturan sidecar
   (Σ tampak +$224,5k padahal benar −$5,7k). Diperbaiki: sidecar-aware + `--top N`;
   tes baru `tests/test_journal_suspects_sidecar.py` (3 tes, fixture deterministik).
2. `tools/journal_validator.py` (K80) sama: melaporkan `PnL=-10665` (kurang tepat) →
   kini `PnL=-5666` as-written ditampilkan berdampingan; tambah `degenerate_rows`.
3. **Dua kebenaran** untuk 2 baris: `0x385f4f` (pct 23.515 → outlier) vs `0x5d2e81`
   (SELL tanpa outcome) dibuang dengan kriteria berbeda oleh alat berbeda → disatukan:
   (a) `|pct as-written| > 10000` = outlier K71e, (b) SELL tanpa `outcome_pct` = cacat.
   Keduanya **tidak dibiayai** (biaya korup 18,59% pada `0x385f4f` dulu terhitung = $185,9 palsu).

**Catatan penting:** flag `>3× median harga token` menandai **240 baris**, tetapi setelah
koreksi sidecar Σ-nya hanya **+$5.045,13** → flag itu **bising** (mayoritas pompa sah).
Jangan pakai flag sebagai bukti phantom; bukti sah = sidecar + kontrak kolom + K71e.

## 9. Item #5 ditutup — kolom PnL NETO (opsi A, 2026-10-10 07:43)

Rumus: `net = usd_real − capital × (entry_cost_pct + exit_cost_pct) / 100`, capital $1.000,
`ec`/`xc` = kolom jurnal sendiri (`estimate_cost_pct` = 0,3% + impact). Baris tanpa `ec`/`xc`
→ fallback **3,5%** (fee 25 bps ×2 + slippage 150 bps ×2, `src/trenches/config.py`).
Sumber tunggal: **`tools/pnl_net.py`** (dipakai validator + viewer; tidak ada rumus kedua).

**Angka jurnal penuh (n=459; 1 baris cacat dibuang):**

| lensa | nilai |
|---|---|
| bruto | −$5.665,84 |
| biaya round-trip | −$20.471,90 (−$44,6/posisi) |
| **NETO** | **−$26.137,74** |
| baris fallback 3,5% | 60 (13,1%) |

Per bulan (UTC): Agu n=4 +153 / −140 / **+13** · Sep n=417 −5.587 / −17.610 / **−23.197** ·
Okt n=38 −232 / −2.736 / **−2.967**.

**Wire-up:** `tools/pnl_net.py` (baru) → `tools/journal_validator.py` (summary `cost_usd`,
`pnl_net` + baris `NETO=`) → `D:/regime-tg-bot/tg_bot.py` (Σ net di `/riwayat`,
kolom `Net$` + `TOTAL … | NET=` di `/summary`, footnote "biaya korup diabaikan").

**Bukti silang (viewer = validator):** dump `_dump_riwayat.py` →
`Σ 15 close: -474$` / `Σ net setelah biaya: -1.396$ (biaya −921$)` ;
`TOTAL: n=460 WR=32% PF=0.92 PnL=$-5,666 | NET=$-26,138 (biaya −$20,472)` —
**identik** dengan `tools/pnl_net.py` (`n=459 NETO -26137.74`).

Viewer di-restart 07:43:59 (bot=1, pid 27608, heartbeat <90 s) — verifikasi PASS.

