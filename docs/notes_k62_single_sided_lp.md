# K62-CANDIDATE — Single-sided USDG LP sebagai akumulasi dip otomatis

**Sumber**: artikel magersih (kurator RH chain) https://x.com/magersih/status/2097961129255506135
(dari X article 2097959419237773312, full-text login-wall — pola K54)
**Tanggal**: 10/09/2026

---

## Pola yang diajarkan (dari screenshot hasil)

- 11 posisi LP kecil $150/posisi ($1.60K total) di pair USDG-meme via lpagent.io
- Single-sided: semua "150 USDG + 0.00 token" = posisi menunggu harga turun ke range
- Hasil 1 jam: unclaimed fee $35.96 (2.2% dari modal), uPnL +0.32%
- Posisi: USDG/GME, USDG/PEZ, KERF/USDG, USDG/ZZZ, dll

## Verifikasi live kita (DexScreener, 10/09)

| Pair | vol 24h | Δ24h | Komentar |
|---|---|---|---|
| PEZ | $502K | +2.3% | fee engine sehat |
| ZZZ | $1.18M | -26.8% | fee tinggi + IL risiko ekstrem |
| KERF | $24K | +22.7% | liq tipis |
| GME | $4.9K | -19.4% | vol rendah, fee mati |

## Esensi strategi

**Single-sided USDG LP = buy-limit order yang menghasilkan fee.**
Uang tetap USDG (risk-off) sambil menunggu harga turun ke range — kalau
token dump masuk range → otomatis terakumulasi + dapat fee. Versi pasif
dari "buy-the-dip".

## Risiko yang tidak dicatat artikel

Token crash MELEWATI range → posisi jadi 100% token rugi, fee nol.
Bukti hidup: posisi JACOB/USDG kita (harga -52% dalam sehari, range
-22%..+11% hampir pasti tertembus). LP meme coin DPR tinggi = tanda
volatilitas ekstrem, bukan undangan menambah likuiditas.

## Integrasi ke fleet (kandidat, JANGAN implement sebelum eval Senin)

Mirror wallet top → token hasil mirror dipantau → pasang single-sided
USDG LP di harga target (support/dip) → kalau wallet top dump, kita
terakumulasi otomatis DENGAN fee (vs beli langsung tanpa fee).
Padanan pasif dari strategi "buy-the-dip-after-whale" (K58).

Ukur: fee yang diperoleh vs IL vs beli-langsung di harga yang sama.

## Related

- K58 follower paper (dual-path A/B)
- K61 lpagent monitor (tools/lpagent_monitor.py)
- Kasus JACOB (out-of-range real)
