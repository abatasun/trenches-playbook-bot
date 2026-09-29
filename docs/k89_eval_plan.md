# K89 Eval Plan — opsi A (29/09/2026)

Keputusan: **tidak ada knob baru**. K89 (`c_entry_min_mcap=$500K`, aktif
26/09 07:29 — NOTE pertama di journal, 77 skip dalam 3 hari) diuji apa adanya.

## Hipotesis yang diuji

> "C_POSTPUMP di mcap ≥$500K menguntungkan"

Bukti historis 31/08–27/09 (mcap saat ENTRY, close balanced):
- ≥$500K: n=104, WR ~44%, net **+$1.836** ($500K-1M terbaik: PF 1.60)
- <$500K: n=175, net **-$15.318** ← seluruh bleed C berasal dari sini
- Trailing bocor hanya sebagai gejala: -$15.371 di band kecil vs -$2.635
  (avg -$41, nyaris BE) di band ≥$500K

## Kriteria eval ulang

- **Trigger**: n≥20 BUY baru ≥$500K post-aktivasi (26/09 07:29+) yang sudah close
- **Metrik**: WR/PF/net **hanya utk entry post-K89** — jangan campur closes token lama
- **Pass indikatif**: PF≥1.2 & WR≥40% (selaras gate T3)
- **Kalau gagal**: BUKAN otomatis ubah angka — opsi ke user: naikkan gate $1M
  atau bekukan lane C. (Data TIDAK mendukung $1M sekarang: $500K-1M PF 1.60)
- Risiko overfit diakui: K89 diturunkan dari journal yang sama (ex-post).
  Data live post-aktivasi = out-of-sample test sesungguhnya.

## Pantauan tambahan (jangan diutak-atik dulu — K82: 1 variabel)

SL hard di band ≥$500K avg -$341 (lebih dalam dari band kecil -$219, n=16).
Pantau; evaluasi hanya jika pola bertahan di n≥20.

## Kode metrik (identik dgn analisis 29/09)

```python
import csv
from collections import Counter
rows = list(csv.DictReader(open(r'D:/bots/trenches-playbook-bot/logs/regime_journal.csv',
                                encoding='utf-8-sig', errors='ignore')))
K89 = 1785091740  # 26/09 07:29 lokal (epoch) — NOTE K89 pertama
buys = [r for r in rows if r['event_kind']=='BUY' and r['regime']=='C_POSTPUMP'
        and int(r['ts'])>=K89 and float(r.get('mcap_usd') or 0)>=500_000]
toks = Counter(r['token'] for r in buys)
sells = [r for r in rows if r['event_kind']=='SELL' and r['regime']=='C_POSTPUMP'
         and r['token'] in toks]
btok = Counter(r['token'] for r in sells)
pnl = [float(r['usd']) for r in sells if r['usd'] and btok[r['token']]==toks[r['token']]]
# n, WR, PF, net standar
```

## Baseline snapshot 29/09 (pembanding)

- Semua regime: n=329, WR 30.4%, PF 0.85, net -$8.158
- C: n=279, PF 0.72, -$13.482 | D: n=46, PF 1.97, +$4.929 | B: n=4, +$394
- Mingguan: W36 0.86 / W37 1.06 / W38 0.61 / W39 0.82 (berjalan)
- Posisi terbuka: 7 (semua C, BUY terakhir 25/09)
- Gate bersih: 2 BUY sub-$500K pasca-26/09 = jam 02:46/05:16 (pra-aktivasi) ✓
