# CEK SHADOW MATI DIAM — vr_entry / bcflip / mkt_blocked (07/12/2026)

**Kesimpulan: TIDAK ADA yang mati diam. Ketiganya sehat — hanya kehabisan bahan
pemicu (2 kasus) atau sengaja tak aktif mengikuti flag eksperimen (1 kasus).**

## 1) regime_shadow_vr_entry.jsonl — "berhenti" 06/12 10:45 UTC ✗ mati
- Baris terakhir = 06/12 10:45:22 UTC — **persis detik yang sama dgn BUY C
  terakhir di jurnal** (0xbcc08d83 dsb). Shadow ini menulis SAAT BUY C terjadi
  (K137: catat vr tiap entry C forward).
- Sejak 06/12 10:45 UTC **tidak ada satu pun BUY C lagi** (07/12 = 0 entry C;
  8.454 NOTE blok: floor mcap $100k K226, distribusi Type-2, stale bar K158).
- Status: **sehat, lapar bahan**. Hidup lagi otomatis saat BUY C berikutnya.
- Data: n=40 baris, hanya 7 ber-vr (bars>=9) → kriteria vonis n≥20 close
  ber-vr masih jauh. Tidak ada tindakan.

## 2) regime_shadow_bcflip.jsonl — "berhenti" 06/12 10:45 UTC ✗ mati
- Trigger sisi "B-dump" (K157): transisi kandidat B READY **saat dump global**
  (mcap_24h_pct < dump_pct). Sisi "C-ok": kandidat C saat pasar OK.
- Kedua sisi terikat event entry-candidate C/B — dan **sumber event C-nya sama
  dgn vr_entry** (BUY/NOTE C yang lolos gate awal). Entry C berhenti 06/12 →
  sisi C-ok ikut berhenti; sisi B-dump butuh kondisi dump yang tidak terjadi
  lagi dalam window itu (B_MOMENTUM tetap aktif 39 baris 06/12, 17 di 07/12 —
  tapi bukan transisi saat dump).
- Status: **sehat, menunggu kondisi pasar**. BUKAN bug. Tidak ada tindakan.

## 3) regime_shadow_mkt_blocked.jsonl — "berhenti" 28/11 12:01 UTC ✗ mati
- Trigger: market-dump gate **AKTIF memblok** BUY (K148). Flag
  `market_dump_gate_enabled=False` sejak **K202 28/11** (eksperimen operator
  3-7 hari, gate dimatikan) → gate tidak memblok apa pun → shadow tidak
  menulis. **Perilaku sesuai desain** (log-only ikut flag).
- Catatan penting: eksperimen K202 sudah berjalan **9 hari** (melebihi window
  3-7 hari) dan **belum ada dokumen evaluasi/vonis** di docs/. Kandidat
  tindak-lanjut: evaluasi counterfactual gate-off (bahan ada di jurnal +
  shadow lama), lalu putuskan gate on/off permanen.

## Implikasi ke riset aktif
- vr_entry K137 & bcflip K157: kemajuan tergantung **kelahiran entry C baru** —
  sementara ini lane C sedang ditekan ketat oleh stack gate (floor $100k
  K226 + distribusi K114 + stale bar). Data shadow C tidak akan tumbuh
  sampai ada sinyal C yang lolos.
- mkt_blocked/K148: satu-satunya yang butuh **keputusan operator** (evaluasi
  K202) — bukan perbaikan teknis.
