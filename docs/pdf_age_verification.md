# Verifikasi PDF Asli — Syarat Umur Token (31/08)

PDF playbook asli (23 halaman, ReportLab) berhasil didownload dari Google Drive
user dan tersimpan permanen di `docs/the_trenches_playbook.pdf`.
Full text diextract (25.738 chars) dan dicek kata demi kata.

## PERTANYAAN USER
1. "Apakah benar di PDF ada syarat umur token?"
2. "Apakah mungkin benar ada persyaratan minimum token umur 72 hari?"
3. (klarifikasi miskomunikasi) "umur token minimal 72 hari"

## JAWABAN VERIFIKASI KATA-DEMI-KATA

### 1. TIDAK ADA syarat umur token EKSPLISIT di PDF
- Kata "umur": 0×
- "24 jam"/"24h"/"48h"/"72 hari": 0×
- Satu-satunya "72" di seluruh PDF = "72 trades" (contoh profil wallet Cielo,
  bukan umur token)
- Checklist entry (bab 15): Liquidity / Holder growth / Top-10 / Dev holding /
  Bundle / Smart wallets / Volume / Social / Price response / Reclaim —
  TIDAK ADA item umur

### 2. YANG ADA: data survival sebagai KONTEKS (bab 1)
> "Dari lebih dari 18,67 juta token Pump.fun... sekitar 68,67% mencatat trade
> terakhirnya pada hari yang sama ketika token dibuat. Hanya sekitar 4,55%
> yang bertahan hingga 90 hari atau lebih."

→ Ini data/deskripsi market (kenapa "buy and forget" tidak cocok), BUKAN
  filter entry dengan angka umur.

### 3. Konsep "lifecycle" muncul 3× — sebagai filosofi:
- "Scalp = mengambil bagian paling repeatable dari price expansion tanpa
  menanggung seluruh lifecycle token" (bab 2)
- "Pada market dengan lifecycle sangat pendek, kesempatan salah sangat besar"
  (bab 24, tentang Full Roundtrip)
- "Strategi yang mengurangi exposure terhadap full token lifecycle biasanya
  lebih masuk akal" (kesimpulan)

## ASAL USUL ANGKA 72 JAM DI BOT KITA (koreksi jujur)
- `max_token_age_s = 24h` = keputusan desain SAYA saat membangun machine
  (sebelum PDF dibaca), berbasis logika memecoin lifecycle + data survival
  yang selaras dengan PDF
- Gate "72 hari" (3× max age) = fix kemarin saat TRUMP ($2.5B, umur 1.5 thn)
  bocor masuk watchlist. Angka 3× adalah pilihan kalibrasi saya.
- Kesimpulan "playbook menyebut lifecycle pendek" = interpretasi filosofi
  PDF yang BENAR arahnya, tapi angka-angkanya (24h/72h) = keputusan
  engineering kita, bukan spesifikasi mage.

## KESIMPULAN
- Miskomunikasi diperjelas: bot menolak token LEBIH TUA dari 72 hari
  (bukan "minimal 72 hari" — itu terbalik)
- PDF TIDAK mensyaratkan umur token secara eksplisit; yang ada adalah data
  survival (68,67% mati hari-1, hanya 4,55% hidup ≥90 hari) yang MENJELASKAN
  kenapa filter umur masuk akal untuk strategi yang "mengurangi exposure
  terhadap full lifecycle"
- Parameter umur di bot = keputusan engineering yang terdokumentasi,
  dapat diubah lewat evaluasi (dengan persetujuan user), bukan dogma PDF
