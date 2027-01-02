# trenches-playbook-bot

Bot paper-trading memecoin lintas chain (Robinhood Chain 4663 + Solana) dengan
workflow riset **prereg → vonis**: setiap ide gate/strategi baru mendapat kode tugas
(K-serie), ditulis preregistrasinya, diuji OOS/backtest, lalu dinilai GUGUR / LOLOS
di commit terpisah. Jurnal keputusan lengkap ada di history commit.

> ⚠️ **Research / paper only.** Bukan perangkat trading siap pakai. Tidak ada
> key pribadi di repo — `.env` di-ignore, `.env.example` hanya placeholder.

## Struktur

| Path | Isi |
|---|---|
| `src/regime/` | Mesin regime (state machine pasar, gate entry) |
| `src/trenches/` | Mesin playbook memecoin (checklist, security gate, wallet layer) |
| `src/follower/` | Paper follower + insider sniper + logwatcher |
| `src/lp_yield/` | Scanner yield LP (Krystal API) |
| `src/major_dip/` | Strategi major-dip |
| `tools/` | Util riset & ops (backfill, counterfactual, verify, restart) |
| `docs/` | Analisis pool, audit, approval, catatan eksperimen |
| `data/` | Snapshot, lessons, hasil replay (bukti point-in-time) |
| `tests/` | Suite pytest |
| `_k2xx_*`, `scripts/` | Tooling ops satu-kali (kill/restart/diag per incident) |

## Menjalankan tes

```bash
python -m pytest -q          # suite penuh
```

## Konfigurasi

```bash
cp .env.example .env         # lalu isi BIRDEYE_API_KEY / GMGN_API_KEY (opsional)
```

Tanpa key: gate holder/security dilewati (tidak memblokir entry paper).

## Runner

`RUN_REGIME.bat`, `RUN_SOLANA.bat`, `RUN_LP_YIELD_LIVE.bat`, `RUN_MIRROR_WINDOW.bat`,
`STOP_LIVE_PAPER.bat` (Windows Task Scheduler).
