# Rancangan: Konsolidasi salinan `.cursor` → satu rumah di `D:\bots\eth-usdc-base-bot`

- **Status:** RANCANGAN — **belum dieksekusi** (menunggu keputusan user)
- **Tanggal:** 2026-10-10 10:42 (SE Asia, UTC+7)
- **Konteks:** lanjutan hygiene repo duplikat. Salinan `trenches-playbook-bot` di `C:\Users\akunp\.cursor\projects\empty-window\` **sudah diarsipkan** ke `D:\bots\_archive\trenches-playbook-bot_cursor-stale_20261010`. Sisa: salinan `eth-usdc-base-bot` (669 MB) di `empty-window`.
- **Sasaran akhir:** satu rumah kode per proyek — `D:\bots\eth-usdc-base-bot` (**repo git**, launcher resmi `RUN_ALL.bat`) + `D:\bots\trenches-playbook-bot` — lalu C: `empty-window\eth-usdc-base-bot` diarsipkan (bebas 669 MB; 544 MB di antaranya `.venv`).

---

## 1. Fakta terverifikasi (bukti, bukan dugaan)

| # | Fakta | Bukti |
|---|---|---|
| F1 | **Tidak ada proses** yang jalan dari salinan C: sekarang | psutil: 0 python.exe dgn cwd `...empty-window\eth-usdc-base-bot`; yang hidup hanya engine trenches (shim 26708 + child 11464) dari D: |
| F2 | 5 bat di D: **hardcode `cd /d C:\...\empty-window\...`** → kalau dijalankan, bot nulis state ke C: (**vektor duplikasi**) | `MONITOR.bat`, `RUN_3BOTS.bat`, `RUN_DCF_PAPER.bat`, `RUN_SWING_CONTINUE.bat`, `RUN_SWING_PAPER.bat` |
| F3 | `RUN_ALL.bat` (D:) **self-locating** (`cd /d "%~dp0"` + `PYTHONPATH=%CD%` + `.venv` relatif) → satu-satunya launcher resmi yang benar | isi `RUN_ALL.bat`; komentarnya sendiri: "JANGAN jalankan MONITOR.bat / RUN_3BOTS.bat lagi — itu penyebab duplikasi" |
| F4 | `.env` C: **identik** dgn D: (sha1 `1589a802a8bd`) | sha1sum keduanya |
| F5 | `src/*.py`: **set file identik**; **1 file beda**: `src/top_detector_cli.py` (**C: lebih baru**: 2026-10-02 01:04, 4.866 B vs D: 2026-08-22, 4.497 B) | hash per-file kedua sisi |
| F6 | Runtime state: `data/` 2 file & `logs/` 14 file beda isi; **C: lebih baru** utk mayoritas (top_detector_state* 10-02 vs 09-23/24) | hash + mtime kedua sisi |
| F7 | Entry root **identik** (38 entri sama, **0 file unik** di masing-masing sisi) → tak ada aset yang cuma ada di C: | daftar dir kedua sisi (excl `.venv/.git/__pycache__`) |
| F8 | venv: dua-duanya **Python 3.14.2**, pandas 3.0.3, numpy 2.4.4; **beda**: web3 **7.16.0 (C:) vs 8.0.0 (D:)**, requests 2.33.1 vs 2.34.2, python-dotenv 1.2.2 vs 1.2.3, eth-account 0.13.7 vs 0.14.0 | `pip` query via masing-masing venv |
| F9 | **24 file `src/` pakai web3** → beda mayor (7 vs 8) = risiko kompat API nyata | grep `from web3\|import web3` |
| F10 | Engine trenches **TIDAK** pakai web3 (modul ABI-nya pure-Python: *"TANPA web3/eth-utils"*) → venv D: aman diturunkan ke web3 7.16 kalau perlu | grep `web3` di `D:\bots\trenches-playbook-bot\src` |
| F11 | **42 file** masih menunjuk jalur C: `.cursor` | inventaris di Lampiran A |
| F12 | **13 task Windows** menunjuk C:, **semuanya `Disabled`** | `schtasks /query /fo CSV /nv /v` → `an_tasks.py` |
| F13 | 6 bat yang dirujuk task itu **hilang di dua sisi** (`bottom_detector_macro/multi.bat`, `daily_summary.bat`, `ab_snapshot.bat`, `health_check_once.bat`, `state_backup.bat`) → task legacy mati; 4 bat trenches (`RUN_COLLECT*.bat`, `RUN_LIVE_PAPER*.bat`) **ada di D:** | cek keberadaan file |
| F14 | 1 job cron **enabled** kena: `Live Paper Eval (Mingguan)` → `live_eval.py` → `C:\...\empty-window\trenches-playbook-bot\logs\live_journal.csv` (**sudah tidak ada** sejak arsip) | grep + `Path.exists()` |
| F15 | 3 job cron ARC (**disabled**) menunjuk `C:\...\empty-window\eth-usdc-base-bot\.venv\...python.exe` + `...\trenches-playbook-bot\tools\arc_*.py` → akan gagal total kalau di-enable sekarang | `jobs.json` |
| F16 | Duplikat script: `dcf/swing_daily_summary.py`, `swing_mfe_mae.py` **identik** di hermes/scripts ↔ repo; `br/dcf/swing_watchdog.py` **beda dan versi hermes/scripts LEBIH BARU** → **hermes/scripts = otoritatif**, salinan repo basi | sha1 + mtime |
| F17 | Tidak ada referensi C: di `D:\regime-tg-bot` (viewer) maupun di Startup aktif (hanya `RUN_REGIME_STARTUP.bat` → D:); 2 bat Startup `.DISABLED_` menyebut C: (inert) | grep + `ls` Startup |

**Konsekuensi F14/F15:** arsip trenches tadi **tidak merusak apa pun yang hidup** (job-nya `silent no-op`, bukan crash: `live_eval.py` `return` kalau file jurnal tak ada). Tapi 3 job ARC mati-total kalau dihidupkan lagi → harus di-repoint saat itu.

---

## 2. Tiga pemicu risiko (kenapa harus bertahap, bukan sekali sapu)

1. **venv web3 7 vs 8** (F8/F9): memindahkan bot eth-usdc ke venv D: bisa meledak di runtime (API web3 v8 berbeda), padahal 8 bot ini sudah lama diuji di web3 7.16.
2. **`br_watchdog.py` men-spawn bot** (`Popen(... cwd=ROOT)` dgn ROOT = jalur C:, blok asset-rotation aktif) → kalau ROOT tidak ikut di-repoint sementara bat sudah ke D:, watchdog akan **menghidupkan salinan C:** = duplikasi kembali.
3. **42 titik referensi + 13 task** (F11/F12): sapu-sekali jalan berisiko meninggalkan satu titik yang menghidupkan jalur mati, jadi harus ada **sapu-verifikasi** di akhir.

---

## 3. Desain eksekusi (5 fase, urut, tiap fase punya gerbang verifikasi)

### Fase 0 — Prasyarat & snapshot (0 risiko, read-only + backup)
- Pastikan **bot eth-usdc tidak jalan** (F1: sudah benar). Kalau user menyalakan nanti, fase 2 & 3 harus diulang setelah dimatikan.
- Snapshot: `git -C D:/bots/eth-usdc-base-bot status --short` disimpan ke `.hermes/plans/_konsol_snapshot_<ts>.txt`; `cp` file yang akan diedit → `*.bak_konsol_<ts>` (bat, scripts, hermes/scripts).
- Catat `pip freeze` venv D: → `_konsol_venv_D_<ts>.txt`.
- **Verifikasi:** jumlah file `.bak_konsol_*` == jumlah file yang akan diedit (nanti).

### Fase 1 — Perbaiki referensi **trenches** → D: (25 script) — aman, tanpa pyc/data
Target: semua `C:\Users\akunp\.cursor\projects\empty-window\trenches-playbook-bot` → `D:\bots\trenches-playbook-bot`.
Cakupan: 25 file di `%LOCALAPPDATA%\hermes\scripts` (Lampiran A kelas **A**), termasuk `live_eval.py` (job enabled).
- **Mekanisme:** patch literal path (bukan regex pintar) per file; utk script yg hanya punya konstanta `ROOT`, ganti jadi absolut D: (script ini tinggal di `hermes/scripts`, tidak bisa self-locating ke repo).
- **Verifikasi:** `grep -rl "empty-window.*trenches-playbook-bot" %LOCALAPPDATA%\hermes\scripts` = **0**; `python -m py_compile` semua file yg disentuh; jalankan 1 sampel read-only (`python live_eval.py`) → exit 0 & tidak `Traceback`.
- **Rollback:** `cp *.bak_konsol_<ts> <nama>` per file.
- **Catatan:** job cron tak perlu diubah (script-nya yg di-repoint). `regime_watchdog.py`, `k16_sl_recovery.py`, dll job-nya `Disabled` → tak ada job hidup yg berubah perilaku.

### Fase 2 — Konsolidasi **eth-usdc** (inti; butuh bot mati — sekarang jendelanya terbuka)
2a. **Sinkron C: → D:** yang lebih baru (F5/F6): `src/top_detector_cli.py` + file runtime state yg C: lebih baru (`data/*`, `logs/*`). Tujuan: detektor tidak re-baseline.
   - Verifikasi: hash kedua sisi sama setelah copy.
2b. **Patch 5 bat** (F2/F3) → jadikan folder-agnostic: ganti `cd /d C:\...\empty-window\eth-usdc-base-bot` menjadi `cd /d "%~dp0"`. Setelah ini, 5 bat itu **tidak bisa lagi** menulis ke C: walaupun dipanggil dari mana pun.
   - Alternatif (kalau user mau kurus): arsipkan 5 bat itu + sisakan `RUN_ALL.bat` saja (mereka duplikat fungsional — isinya subset `RUN_ALL`).
2c. **Patch 7 script repo** (`scripts/*.py`, F11 kelas B): `Path(r"C:\...")` → `Path(__file__).resolve().parents[1]` (self-locating, tahan pindah folder).
2d. **Patch hermes/scripts kelas B/C/D** (9 file: `br_watchdog.py`, `dcf_watchdog.py`, `swing_watchdog.py`, `dcf_daily_summary.py`, `swing_daily_summary.py`, `swing_mfe_mae.py`, + 3 file ber-`.env`/venv) → absolut ke `D:\bots\eth-usdc-base-bot` & `D:\bots\eth-usdc-base-bot\.venv-legacy` (lihat Fase 2e).
2e. **GATE KOMPAT VENV** (keputusan berbasis bukti, bukan asumsi):
   1. Uji import + smoke baca on-chain dari **venv D: (web3 8)**:
      `cd D:/bots/eth-usdc-base-bot && .venv/Scripts/python.exe -c "import src.<modul_web3>; ..."` untuk 8 entrypoint (`-m src.accumulator_swing_cli --help` dst, dan 1 panggilan baca RPC read-only).
   2. **Aturan keputusan:**
      - **LOLOS** → pakai `.venv` D: (paling bersih; 544 MB C: ikut terarsipkan).
      - **GAGAL** → pindahkan (bukan salin) `.venv` C: ke `D:\bots\eth-usdc-base-bot\.venv-legacy` lalu arahkan bat ke situ. **Ini jalur default yang gue rekomendasikan** karena: (i) nol risiko API utk 8 bot yg sudah terbukti di web3 7.16, (ii) tetap satu rumah folder, (iii) reversibel, (iv) hemat tetap 669 MB - 0 (venv pindah, bukan duplikat) — yg hilang cuma `.git` 7,3 MB + data 44 MB + logs 72 MB salinan.
      - Catatan F10: menurunkan web3 venv D: ke 7.16 (opsi ketiga) **aman bagi engine trenches** karena engine tak pakai web3.
   - **Verifikasi:** `python -c "import web3;print(web3.__version__)"` di venv terpilih; jalankan satu bot `--help`/`--dry-run` → exit 0.
3. **Verifikasi fase:** `grep -rIl "empty-window" D:/bots/eth-usdc-base-bot --exclude-dir=.venv* --exclude-dir=.git --exclude-dir=__pycache__ --exclude-dir=.hypothesis --exclude-dir=logs` = **0** (logs historis dibiarkan).

### Fase 3 — Task Scheduler (13 task `Disabled`, F12/F13)
- 4 task Trenches* → repoint ke `D:\bots\trenches-playbook-bot\...` (file-nya ada, F13) **atau** hapus kalau tak dipakai lagi.
- 9 task eth-usdc dgn bat hilang (F13) → **hapus** (dead reference) atau repoint ke padanan `RUN_ALL.bat`-nya.
- **Verifikasi:** `schtasks /query /fo CSV /nh /v | grep empty-window` = 0 baris.
- **Rollback:** XML tiap task diekspor dulu: `schtasks /query /tn <nama> /xml > _konsol_task_<nama>.xml`.

### Fase 4 — Arsip salinan C:
- Pindah `C:\Users\akunp\.cursor\projects\empty-window\eth-usdc-base-bot` → `D:\bots\_archive\eth-usdc-base-bot_cursor_<ts>` (pindah, bukan hapus; rollback = pindah balik).
- **Verifikasi:** `git -C <arsip> log --oneline -1` & `git fsck` utuh; `.env` masih ada di arsip; `du -sh` tercatat; **sapu akhir** `grep -rIl empty-window` di `D:\bots` + `%LOCALAPPDATA%\hermes\{scripts,cron}` → sisanya hanya teks historis/peringatan.
- Hapus permanen **setelah 7–14 hari** tanpa insiden.

### Fase 5 — Hygiene ikutan (opsional)
- Repo `D:\bots\eth-usdc-base-bot\scripts\*watchdog*.py` & `*_summary.py` = salinan **basi** dari hermes/scripts (F16) → hapus atau jadikan satu sumber (symlink/tidak diduplikasi) supaya tidak drift lagi.
- Rapikan `empty-window` yang kini kosong; sisakan bila Cursor masih perlu folder workdir.
- Bersihkan `.hypothesis/` (menyimpan jejak path) dan temp file probe.

---

## 4. Verifikasi akhir (bukti wajib sebelum bilang "beres")

1. `grep -rIl "empty-window" %LOCALAPPDATA%\hermes\scripts %LOCALAPPDATA%\hermes\cron\jobs.json` → hanya teks peringatan (0 referensi jalur aktif).
2. `grep -rIl "empty-window" D:/bots/eth-usdc-base-bot --exclude-dir=... ` → 0 (selain `logs/` historis).
3. `schtasks /query /fo CSV /nh /v | grep empty-window` → 0.
4. Bot eth-usdc: minimal `--help`/dry-run dari `RUN_ALL.bat` exit 0 (atau, kalau user mau, run paper sesungguhnya lalu cek state nulis ke **D:**).
5. Engine trenches: **masih 1 instance**, jurnal tetap 30 kolom, 0 traceback baru (regresi no-op).
6. Arsip: `git log` + `git fsck` bersih; `du -sh` salinan C: hilang dari C:.

---

## 5. Risiko & mitigasi

| Risiko | Dampak | Mitigasi |
|---|---|---|
| web3 7→8 bikin bot error | bot paper gagal start | Gate Fase 2e; default = pertahankan `.venv-legacy` |
| Watchdog spawn jalur lama (`br_watchdog.py` ROOT) | duplikasi bot | Patch 2c/2d sebelum arsip; grep penyapu Fase 3 |
| State hilang/tercampur | posisi detektor reset | 2a sinkron C:→D: lebih baru; backup sebelum copy |
| Job cron mati diam-diam | kehilangan laporan | Fase 1 + cek job enabled (`Live Paper Eval`) sebelum Senin 09:00 |
| Arsip ternyata masih dipakai | bot/script error | Arsip = pindah (reversibel), hapus permanen ditunda 7–14 hari |

---

## 6. Yang **tidak** disentuh

- Logika bot (entry/exit/SL/TP/trailing), gate `distribution_blocked`, K33/K50, R1/R2.
- Engine trenches live: pid 26708/11464, `logs/regime_state/*`, jurnal 30 kolom.
- Isi `.env` (tidak ada key yang dibaca/ditulis ulang, hanya jalur file yang di-repoint).
- Salinan `logs/` historis: dibiarkan sebagai jejak audit.

---

## 7. Keputusan yang dibutuhkan dari user (3 tombol)

1. **Fase 1 sekarang?** (perbaiki 25 referensi trenches → D:; aman, tanpa downtime, menutup sisa akibat arsip tadi) — rekomendasi: **YA**.
2. **Venv: `.venv` D: (web3 8) atau pertahankan `.venv-legacy` (web3 7.16) pindahan dari C:?** — rekomendasi: **mulai dengan `.venv-legacy`**, uji web3 8 belakangan (reversibel). Keyakinan gate lolos di web3 8: ~60/40.
3. **5 bat legacy: repoint self-locating atau arsipkan** (sisakan `RUN_ALL.bat`)? — rekomendasi: **repoint** (lebih konservatif), arsipkan setelah yakin sebulan.

---

## Lampiran A — Inventaris 42 file referensi jalur C: `.cursor`

| scope | file | kelas | jml |
|---|---|---|---|
| hermes/scripts | `br_watchdog.py` | B-usdc | 1 |
| hermes/scripts | `consensus_allchain_tick.py` | A-trenches,D-env | 3 |
| hermes/scripts | `dcf_daily_summary.py` | B-usdc | 1 |
| hermes/scripts | `dcf_watchdog.py` | B-usdc | 1 |
| hermes/scripts | `follower_paper_tick.py` | A-trenches | 1 |
| hermes/scripts | `k10_trigger_check.py` | A-trenches | 1 |
| hermes/scripts | `k15_whale_watch.py` | A-trenches | 1 |
| hermes/scripts | `k16_sl_recovery.py` | A-trenches | 1 |
| hermes/scripts | `k17_wallet_accum.py` | A-trenches | 1 |
| hermes/scripts | `k17_whale_hunter.py` | A-trenches | 1 |
| hermes/scripts | `k8_snapshot.py` | A-trenches | 1 |
| hermes/scripts | `live_eval.py` | A-trenches | 1 |
| hermes/scripts | `logwatcher_tick.py` | A-trenches,D-env | 2 |
| hermes/scripts | `lp_rebalance_alert.py` | A-trenches | 1 |
| hermes/scripts | `lp_yield_watchdog.py` | A-trenches | 1 |
| hermes/scripts | `major_dip_watchdog.py` | A-trenches | 1 |
| hermes/scripts | `orphan_positions_watch.py` | A-trenches,D-env | 2 |
| hermes/scripts | `regime_quick_watch.py` | A-trenches | 2 |
| hermes/scripts | `smartmoney_eval.py` | A-trenches,C-venv | 2 |
| hermes/scripts | `smartmoney_study.py` | A-trenches,C-venv | 2 |
| hermes/scripts | `smartmoney_watch.py` | A-trenches | 1 |
| hermes/scripts | `swing_daily_summary.py` | B-usdc | 1 |
| hermes/scripts | `swing_mfe_mae.py` | B-usdc | 1 |
| hermes/scripts | `swing_watchdog.py` | B-usdc | 1 |
| hermes/scripts | `trenches_audit.py` | A-trenches,C-venv | 2 |
| hermes/scripts | `trenches_monitor.py` | A-trenches,X-lain | 2 |
| hermes/scripts | `trenches_selfheal.py` | A-trenches | 1 |
| hermes/scripts | `wif_analyze.py` | A-trenches | 1 |
| hermes/scripts | `wif_watch.py` | A-trenches | 1 |
| hermes/scripts | `x_alpha_monitor.py` | A-trenches,D-env | 2 |
| repo/bat | `MONITOR.bat` | B-usdc | 2 |
| repo/bat | `RUN_3BOTS.bat` | B-usdc | 1 |
| repo/bat | `RUN_DCF_PAPER.bat` | B-usdc | 1 |
| repo/bat | `RUN_SWING_CONTINUE.bat` | B-usdc | 1 |
| repo/bat | `RUN_SWING_PAPER.bat` | B-usdc | 1 |
| repo/scripts | `audit_asset_rotation.py` | B-usdc | 1 |
| repo/scripts | `br_watchdog.py` | B-usdc | 1 |
| repo/scripts | `dcf_daily_summary.py` | B-usdc | 1 |
| repo/scripts | `dcf_watchdog.py` | B-usdc | 1 |
| repo/scripts | `swing_daily_summary.py` | B-usdc | 1 |
| repo/scripts | `swing_mfe_mae.py` | B-usdc | 1 |
| repo/scripts | `swing_watchdog.py` | B-usdc | 1 |

Kelas: **A-trenches** = → `D:\bots\trenches-playbook-bot` · **B-usdc** = → `D:\bots\eth-usdc-base-bot` · **C-venv** = interpreter `...\eth-usdc-base-bot\.venv\Scripts\python.exe` · **D-env** = jalur `.env` · **X-lain** = jalur lain (perlu dibaca per file).

**X-lain (`trenches_monitor.py`) terbaca:** `ROOT = Path(r"C:\...\empty-window")` dipakai untuk `JOURNAL = ROOT / "trenches-playbook-bot" / "logs" / "live_journal.csv"` — sumber sama dengan `live_eval.py`. Fix: `ROOT = Path(r"D:\bots")`. Catatan: `D:\bots\trenches-playbook-bot\logs\live_journal.csv` **ada tapi basi** (31 Agu, 779 B) → job ini praktis dorman, bukan kritis.

## Lampiran B — 13 task Windows `Disabled` yang menunjuk C:

`BottomDetectorBot`, `BottomDetectorMacro`, `BottomDetectorMulti`, `DailySummaryBot`, `EthBot_ABSnapshot`, `EthBot_DailySummary`, `EthBot_HealthCheck`, `EthBot_StateBackup`, `TopDetectorBot`, `TrenchesCollect`, `TrenchesCollectRH`, `TrenchesLivePaper`, `TrenchesLivePaperRH`.

---

## LOG EKSEKUSI — 2026-10-10 (mode "gas semua runtut")

Kerja di `D:/bots/_konsol_20261010/` (skrip + laporan), semua bukti tersimpan di sana.

- **Fase 0 ✅** backup 82 file (`*.bak_konsol_*` gel-1 45 + gel-2 23, `*.bak_sync_*` 14) + export 13 XML task → `tasks_xml/`. Prasyarat: 0 proses dengan exe/cwd di `C:/Users/akunp/.cursor/**`.
- **Fase 0b ✅ GATE VENV** — level-1: 8/8 entrypoint `--help` exit 0 di kedua venv. level-2 (baca on-chain nyata lewat modul repo): chain 8453, block 52.409.403/405, pool slot0+liquidity terbaca, ETH $2.492,78 **identik di kedua venv** → **LOLOS**. Keputusan: pakai `.venv` D: (web3 8.0.0). Bukti tambahan: suite repo trenches **672 passed, 2 skipped in 78,57 s**; 2 collection-error di `scripts/` (butuh key CDP; impor `src.backtest.sweep` hilang) = **pre-existing**.
- **GATE VENV ARAH LAWAN (penguat keputusan):** engine `regime_live` yang HIDUP (PID 11464 shim + 26708) memakai interpreter `D:/bots/eth-usdc-base-bot/.venv/Scripts/python.exe` → venv D: tidak boleh diganggu, dan justru inilah alasan `.venv-legacy` (pindahan C:) dibatalkan.
- **Fase 1 ✅** gelombang-1 **45 file / 58 penggantian** (hermes/scripts + repo + trenches/scripts); gelombang-2 **23 file / 27 penggantian** (live-executor, archived_bots 4, src/follower 3, src/trenches, tests 3, tools 11). `hermes/cron/jobs.json` **8 penggantian** (JSON valid; terverifikasi BERTAHAN setelah scheduler menulis ulang file pada 12:10 → `empty-window=0`, `D:/bots=21`).
- **Fase 2a ✅** 548 identik · 24 beda · **14 disalin C→D** (semua `top_detector_state*` + `watchdog_br_state.json` + `src/top_detector_cli.py`) · **0 file hanya-di-C** (data/logs/src/scripts/config/backtest maupun level root).
- **Fase 2b ✅** 5 bat jadi self-locating (`cd /d "%~dp0"`, `PYTHONPATH=%CD%`).
- **Fase 2c ⏭️ sengaja dilewati** — 7 script repo dibiarkan memakai absolut `D:/bots/...` (sudah benar, reversibel, dan lebih mudah diaudit daripada `Path(__file__).parents[1]`).
- **Fase 3 ⚠️ SEBAGIAN** — 13 task **semua targetnya ADA di D:** (banyak di `scripts/`) → keputusan **repoint 13/13, tidak ada yang dihapus**; tetapi `Set-ScheduledTask` dari shell non-elevated = **Access is denied**, jadi 13 XML sudah diekspor untuk rollback dan eksekusinya menunggu `k3_APPLY_ELEVATED.cmd` dijalankan manual (UAC).
- **Fase 4 ✅** arsip `C:/Users/akunp/.cursor/projects/empty-window/eth-usdc-base-bot` → `D:/bots/_archive/eth-usdc-base-bot_cursor-stale_20261010_1207`: 19.280 file / 656.643.625 B, verifikasi list-only robocopy RC=0 & 0 baris → sumber dihapus; **C: bebas +658 MB** (31.261 → 31.919 MB). Catatan: pass verifikasi pertama **cacat** (lupa `/NFL /NDL` sehingga tabel direktori terbaca sebagai "diff"); diulang dengan cara benar sebelum menghapus — hapus hanya dijalankan setelah verdict bersih.
- **Fase 5 ✅** sisa referensi `empty-window` di kode aktif = **6 file `data/authenum_*` + `data/tg_monitor/parse_gege*`** yang **sengaja tidak disentuh** (di luar lingkup) + 4 baris **komentar**.
- **Temuan tambahan (penting):** `C:/Users/akunp/AppData/Local/Temp/attr.py` (file sisa) **men-shadow paket `attrs`** → menjalankan skrip Python apa pun dari folder Temp membuat `aiohttp`/`web3` gagal dengan `TypeError: 'str' object is not callable`. Semua skrip dijalankan dari `D:/bots/_konsol_20261010/`, bukan Temp.
- **Status gateway:** HIDUP (PID 17580 `hermes_cli.main gateway run`, 18128, 15960) — `gateway_running: false` di output `cronjob list` adalah false-negative (lihat job D1 yang fire 12:10:01).
