# K53-Note — Thread TheMaran "FOMO Exit Liquidity" & Data Copy-Intent Kita

**Tanggal**: 09/09/2026
**Sumber**: https://x.com/TheMaran/status/2096863679082119541
**Konteks**: user minta cek satu-per-satu project di post, cari data yang bisa diuji.

---

## 1. Isi thread

Judul: "how to actually trade on fomo without becoming exit liquidity"
> everybody already has gmgn and axiom. the edge is new tools built on top of fomo

1. **@trademofo** — TG copy bot; mirror buys/sells hingga 20 wallet; TP/SL
   otomatis; klaim jualan utama: **"fills before the fomo ping"**
2. **@TradeVerus** — landing page copy-trading; leaderboard:
   - Unipcs (@unipcs) **+$6.265.097**
   - DumbCrayonEater (@DumbCrayonEater) **+$4.179.553**

## 2. Hasil verifikasi satu-per-satu

| Item | Metode cek | Hasil |
|---|---|---|
| trademofo.com / mofo.trade / .xyz | DNS + HTTP | ❌ tidak resolve |
| tradeverus.com | DNS + HTTP | ❌ tidak resolve |
| DDG search kedua tool | html.duckduckgo + lite | ❌ tidak ada hasil signifikan |
| Unipcs di journal kita | grep regime_journal.csv | token UNIPCS[SM] masuk radar SM 06/09 (net-buy $407, 4 wallet) — bukan wallet trader besar |
| KOL feed GMGN RH | `track kol --chain robinhood` | ✅ HIDUP — 50 trades, `maker_info.twitter_username` tersedia (yodacalls, Cupseyy, MageArez, dll), tag `["kol","fomo","smart_degen"]` |

Kesimpulan tools: **tidak bisa dimanfaatkan langsung** — tak ada API publik,
domain mati/tak terverifikasi, produk closed-beta. Tapi thread-nya
mengandung 3 insight yang terbukti oleh data sendiri (bawah).

## 3. INSIGHT #1 — "fills before the fomo ping" memvalidasi K52

Copy bot berlomba keluar/masuk **sebelum** sinyal ping publik. Konsekuensi:
- Sinyal kanal (ping) = informasi yang sudah dipakai bot tercepat
- Yang bereaksi setelah ping = **exit liquidity** bot-bot itu
- Implikasi fleet: masuk SETELAH fomo ping = chase top; keluar SEBELUM
  distribusi massal = desain K52 (DS dari holders/liq netflow).
  Tesis K52 justru diperkuat oleh tool yang mencari untung dari kebalikannya.

## 4. INSIGHT #2 — Copy-intent [SM] kita UNDERPERFORM (data sendiri)

Journal penuh 01–09 Sep (220 SELL):

| Kategori | n | WR | Mean | PF | Net USD |
|---|---|---|---|---|---|
| **[SM] discovery** | 28 | **25%** | **-16.1%** | **0.53** | **-$2.281** |
| non-SM (majors/watchlist) | 192 | 35% | -0.8% | **1.12** | **+$3.271** |

Artinya: mengikuti "smart money" mentah (flag [SM], tanpa gate tambahan)
= rugi beruntun. Konsisten dengan temuan sebelumnya:
- K38: aggregate WR whale top = 39%
- K40: SNIPER cuma 10 dari 108 wallet fomo.family
- K52 desain: copy harus lewat gate perilaku, bukan label

**Kandidat keputusan (untuk evaluasi Senin)**:
- Opsi A: tarik flag [SM] dari fast-lane discovery (hemat pacing, kurangi
  sumber loss); SM tetap ter-track sebagai data, bukan kandidat entry
- Opsi B: pertahankan tapi wajib lewat gate tambahan (mis. harus lolos
  B-quality + tidak DEAD-regime) — hitung counterfactual dulu
- Opsi C: status quo — ditolak jika PF [SM] tidak membaik di data berikutnya

## 5. INSIGHT #3 — KOL feed GMGN = kandidat K53 (discovery kecil)

`track kol --chain robinhood --limit 200 --raw` → trades + twitter_username
+ tags per maker. 1 call/cycle (mirip K28 SM-flow). Nilai: KOL sering
sebelum fomo ping; tapi GATE wajib (lihat #4) — jangan langsung [KOL] flag.

## 6. Patokan logika pasar (dari diskusi yang sama)

Piramida pembeli memecoin RH: base demand → momentum trader → smart money →
fomo retail (tipis). Exit terbaik = sebelum lapisan atas habis.
DS komposit K52 (S1 pyramid / S2 whale profit-taking / S3 liq dry-up /
S4 cost-basis) = matematisasi piramida ini — lihat
`docs/notes_k52_distribution_score.md`.

## 7. Related

- K52 design: commit eb72ddf
- K51 instrumentasi: commit 9ba7f05
- K50 cut-loss exit-only: commit 4406ff9
- K38 whale-tape / K40 archetypes: references/k37-k38-fomo-whale-case.md
