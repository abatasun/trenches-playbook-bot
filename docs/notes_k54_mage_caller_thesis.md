# K54-Note — Artikel Mage: "Menakar Relevansi Peran Caller"

**Tanggal**: 09/09/2026
**Sumber**: https://x.com/magersih/status/2097328131535515977
            Artikel X: "Fomo Thesis & Pumpfun Callout, Social Trade-Fi Era,
            Menakar Relevansi Peran Caller"
**Akses**: title + preview_text via syndication (195 char). Isi penuh
login-wall (pola sama dgn artikel X sebelumnya — jangan buang waktu).

---

## 1. Tesis yang terbaca dari preview

> "Selama beberapa tahun, cara paling mudah mencari alpha di crypto adalah
> mengikuti orang yang kelihatan lebih cepat dari kita. Ada caller di CT.
> Dia menemukan token lebih dulu, menulis tesis, lalu..." [terpotong]

Artikel tentang MENAKAR (mengukur ulang) relevansi CALLER di era Social
Trade-Fi — topik yang datanya bisa diuji dgn fleet sendiri.

## 2. Uji tesis caller dgn data fleet (5 token dari call gegemage/shiroalpha)

CA dari cron output monitor caller (15 unik) yang masuk journal: 5 token.

| Token | Events | SELL outcome | Interpretasi |
|---|---|---|---|
| PAIR | 13 | **+4%, +66%** | caller benar, bot ikut untung |
| JINQIAN | 22 | **-51%, -36%** | caller salah / bot telat |
| 0x8ac369, 0x093af7 (PRM), 0x6ad6aa | 4-18 | belum bisa exit | **ghost token / gate** |

**Temuan kunci**: PRM dari call Shiro naik **+85%** (cron 09/09) tapi bot
TIDAK bisa memotongnya — tracked sebagai **ghost token** (pool-as-token,
0 pairs di DexScreener). Pool migration K48a (pola RKST) = solusi
operasional untuk call-caller berikutnya yang terkena masalah sama.

## 3. Pelajaran (untuk evaluasi Senin)

1. **Caller benar ≠ selalu untung** — JINQIAN dari call juga -51%. Nilai
   caller adalah WAKTU (menemukan lebih awal), bukan jaminan arah.
2. **Infrastruktur lebih menentukan dari sinyal**: PRM bisa dipotong kalau
   ghost-issue diselesaikan — sinyal sudah benar, eksekusi yang gagal.
3. **K51/K52 tetap penentu exit**: caller menemukan token, on-chain
   behavior yang menentukan kapan keluar.

## 4. Action items

- [ ] PRM (0x093af7...9142): kandidat pool migration (pola K48a-RKST) —
      cek pool alternatif yang bars-unit benar, agar call-caller berikutnya
      bisa dieksekusi
- [ ] Evaluasi Senin: masukkan "caller-tag" ke analisis [SM] flag decision
      (K53 note: [SM] PF 0.53 vs non-SM 1.12)
- [ ] KOL feed GMGN (K53): sumber discovery kandidat — gate wajib

## 5. Related

- K53-note TheMaran: docs/notes_k53_maran_fomo_exit_liq.md ([SM] PF 0.53)
- K48a pool migration RKST: docs/notes_k52_distribution_score.md §pool
- K38/K40 whale & archetypes: references/k37-k38-fomo-whale-case.md
