# K72-DESIGN — Insider-Like Scoring System

**Status**: DESAIN SIAP, implement post-eval (±3-4 jam)
**Tujuan**: mengganti label "insider" dengan POLA yang terukur

---

## Masalah yang dipecahkan

"Insider asli" tidak bisa dibuktikan dari on-chain (motif tak tertulis).
Yang bisa dideteksi: POLA statistik yang menyerupai insider — dan itu
cukup untuk mirror/sniper (yang penting hasil, bukan motif).

## 3 Metrik scoring

### [A] PRE-PUMP RATE (bobot 40%)
% entry yang terjadi SEBELUM pump ekstrem (≥50% dalam 24 jam setelah
whale masuk). Insider beli dulu → pump menyusul. FOMO beli setelah pump.

### [B] BOTTOM-CATCH RATE (bobot 30%)
% entry saat token drawdown ≥30% dari 24h-high. Insider akumulasi di
ketakutan; FOMO beli di euforia.

### [C] CROSS-TOKEN CONSISTENCY (bobot 30%)
Pola A+B terulang di ≥3 token berbeda? Kebetulan sekali; keahlian
terulang. Kasus CASHCAT (PF 14 dari 1 token) otomatis tersaring.

## Rumus

```
score = prePumpRate*40 + bottomCatchRate*30 + consistency*30

>= 70  : INSIDER-LIKE (watchlist sniper utama)
50-69  : SMART-MONEY (mirror biasa)
< 50   : FOMO/scattergun (skip)
```

## Sumber data

- Entry-time whale per token: K63c journal + mirror journal ✓ sudah ada
- Price history per token: **BACKFILL dexscreener** — hambatan utama
  (±3-4 jam kerja + rate-limit management)

## Cara kerja

1. Untuk tiap whale wallet (K17 232 + insider 4 + mirror 13)
2. Ambil semua entry + price history token tsb
3. Hitung: pump sebelum atau sesudah entry?
4. 3 metrik → skor → ranking

## Output

Ranking wallet insider-like terverifikasi → watchlist sniper jalur C
yang teruji polanya (bukan label).

## Kaitan
- K64: verifikasi JUGGERNAUT (insider asli + sandwich filter)
- K65a/K71a: bot sniper + watchlist
- K69: whale-first narrative-later template
- K70: holding-style match (asteroid)
