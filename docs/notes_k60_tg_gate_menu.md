# K60-DESIGN — Gate Custom via Menu Telegram (Follower Bot)

**Tanggal**: 10/09/2026
**Status**: DESAIN — implementasi setelah T2 gate stabil (roadmap di bawah)
**Prasyarat**: T2 gate jalan (paper) + setelan terbukti dari A/B

---

## 1. Konsep

User mengatur gate follower bot langsung dari Telegram (menu perintah),
tanpa menyentuh kode. Semua perubahan ter-audit-log, hanya chat_id owner
yang diterima.

## 2. Infrastruktur yang sudah ada (tidak perlu bangun)

| Komponen | Status |
|---|---|
| TELEGRAM_BOT_TOKEN + CHAT_ID | ✅ eth-usdc-base-bot/.env |
| Pattern kirim `_tg_send` | ✅ dipakai alert regime |
| Config eksternal per-bot | ✅ pola SWING_* env (30+ param) |
| Follower state JSON | ✅ gate config tinggal file JSON per-tick |

## 3. Skema perintah

```
/follow_status                 → posisi mirror, WR/PF per wallet, edge-decay summary
/follow_gate                   → tampilkan setelan gate aktif
/follow_gate set <param> <nilai> → ubah parameter (validasi + konfirmasi)
/follow_wallet list            → daftar shortlist + performa
/follow_wallet add <0x...>     → tambah wallet (cek format + duplikat)
/follow_wallet remove <0x...>  → keluarkan
/follow_pause                  → hentikan mirror sementara
/follow_resume                 → lanjutkan
```

## 4. Parameter gate yang dapat diatur (T2 outputs)

| Parameter | Default awal | Sumber keputusan |
|---|---|---|
| pump_max_pct | TBD dari data T1 (kasus ND4 23:36) | filter waktu entry |
| market_pause | on (K56) | filter pasar lokal |
| min_liquidity_usd | 50.000 (K7) | filter kualitas token |
| max_open_positions | 20 | kapasitas (pola K26) |
| sl_style | k50 (−12% MFE<10%) | exit mirror |
| wallet_pf_min | 1.2 | filter wallet |
| wallet_wr_min | 40 | filter wallet |
| follow_enabled | true | kill-switch |

## 5. Keamanan

- Bot HANYA merespon chat_id = TELEGRAM_CHAT_ID owner (ada di .env)
- Perintah dari chat lain → diabaikan + log percobaan
- Semua perubahan config → audit-log (timestamp, nilai lama→baru)
- Validasi: angka dalam range masuk akal, address 40-hex, tidak ada
  perintah yang bisa mengeksekusi kode
- Bot ini PAPER selamanya sampai T3 — tidak ada koneksi private key

## 6. Implementasi (±1 hari, setelah gate stabil)

1. `src/follower/tg_menu.py` — long-polling handler (~150 baris)
2. `data/follow_gate_config.json` — config file (dibaca per-tick follower)
3. Handler perintah + validasi + audit-log
4. Jalankan sebagai proses terpisah (satu loop polling Telegram)
5. Test: unit validasi perintah + smoke menu via chat pribadi

## 7. Roadmap lengkap (update)

```
T1 paper (LIVE) → T2 gate (paper, ±2 minggu) → T2-TG menu (±1 hari)
→ T3 live kecil (keputusan user, burner wallet)
```

## 8. Related

- K57 wallet intelligence: docs/notes_k57_wallet_intelligence.md
- K58 T1 follower paper: commit 7cb823c
- K59b dua-jalur A/B: commit 088d937
- K56 market gate lokal: docs/notes_k56_local_market_gate.md
