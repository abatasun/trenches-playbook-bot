# K66 — leak.me ("alpha, leaked") — platform tracker akun X RH chain

**Sumber**: https://leak.me/ | **Tanggal**: 12/09/2026
**Jenis**: Platform monitoring akun X (Twitter) yang berpotensi launch token
di Robinhood Chain — "alpha, leaked" = mendeteksi akun sebelum launch.

---

## Apa ini

Tracker **90 akun X** (dev account, project, korporat) yang dipantau
sebagai kandidat peluncur token di RH chain. Tiap akun punya:
- followers_cnt + notable_kols_cnt (berapa KOL yang follow)
- followers_types breakdown (Degen / CORPORATE / VC)
- one_day_followers_change (lonjakan follower = sinyal pre-launch)
- trending_info (narasi + ticker + Δ24h)

## Data terverifikasi (ekstrak source)

- 90 akun ter-track (fruitflydev → FLYBRAIN, pointfarmcap → STONK,
  overcallfi, hashcats_rh, projectmars_rh, dst.)
- 63 ticker trending: FLYBRAIN +179%, EMBER +250%, Rialto +1889%,
  STONK +57%, CME +17%, OPEN, AI...
- Akun top by KOL-followers: @askvenice (144 KOL), @thsottiaux (135),
  @arc (132), @bot Grok (118), @pmarca (109)
- Tipe followers agregat: Degen 3.859, CORPORATE 1.630, VC 545

## Nilai untuk fleet

1. **Pre-launch detection**: akun dengan follower-spike + narasi muncul
   = kandidat launch berikutnya → bisa mirror lebih awal dari K17
2. **KOL credibility score**: notable_kols_cnt + tipe followers =
   filter kualitas akun (VC/CORPORATE tinggi = legitimasi)
3. **Narrative tracking**: trending_info menjelaskan KENAPA token
   bergerak (kasus CME, JUGGERNAUT, EMBER — semua ada di sini)
4. **Intersection dengan whale K17**: akun dev + whale holder = sinyal ganda

## Batasan

- Data akun X, bukan on-chain — perlu verifikasi lanjutan
- 90 akun saja (manual curation)
- Tidak ada API publik (data embedded di page)

## Status

CATATAN SAJA — tidak diintegrate sekarang (disiplin pre-eval Senin).
Kandidat integrasi: follower-spike alert (murah, 1 fetch per hari).

## Channel Telegram: t.me/leakmealpha (12/09)

Feed otomatis 5 tipe sinyal (format konsisten, regex-friendly):
1. **PRE-LAUNCH** — akun belum punya kontrak tapi KOL mulai follow
   (contoh: @tradeons1, 20 KOL/24h, no contract) = sinyal paling awal
2. **NEW PROJECT** — deteksi follow: @pmarca → Fruit fly dev → FLYBRAIN +179%
3. **ALPHA CALL** — KOL pilih token (spacepixel → FLYBRAIN vs early GOAT)
4. **LIVE CAMPAIGN** — hashcats mining; xlayer $5M RWA (LP USDG split
   100K, pair list 18 Sep) ← langsung relevan LP user
5. **QUIET INTEREST** — institusional di-follow KOL, belum ada token

Integrasi (post-eval Senin, ±1 jam): fetch t.me/s/leakmealpha per jam,
parse 5 tipe, alert TG kalau PRE-LAUNCH/NEW PROJECT baru + KOL >=5.
= sumber sinyal paling awal dalam pipeline (sebelum K17 whale & mirror).
