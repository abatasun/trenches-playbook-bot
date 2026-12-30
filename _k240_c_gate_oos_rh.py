# K240 — OOS split-waktu gate lane C (RH / trenches-playbook-bot). READ-ONLY, 0 API.
#
# Prereg (ditulis SEBELUM melihat hasil OOS):
#   V1 "blok semua entry lane C":
#     - PASS  jika C_OOS net <= 0 (konsisten dgn TRAIN net < 0)
#     - FAIL  jika C_OOS net > 0 (arah berbalik antar split -> jangan pasang gate)
#   V2 sub-gate mcap entry C (EKSPLORATIF, dari distribusi TRAIN saja):
#     - disebut kandidat hanya jika konsisten TRAIN dan OOS dgn threshold SAMA
#     - satu split lolos saja = GUGUR (preseden filter-mcap 10-13/10)
#   Metrik = USD PnL jurnal (signed), WR, PF. Gate-safe: fitur dari baris BUY saja.
#   Phantom screen satu arah: SELL px > 3x median 30 SELL sebelumnya per token = karantina.
import csv, datetime, statistics
from collections import defaultdict

WIB = datetime.timezone(datetime.timedelta(hours=7))
START_TS = datetime.datetime(2026, 11, 28, 0, 0, tzinfo=WIB).timestamp()
SPLIT_TS = datetime.datetime(2026, 12, 3, 0, 0, tzinfo=WIB).timestamp()  # TRAIN | OOS
JURNAL = r"D:\bots\trenches-playbook-bot\logs\regime_journal.csv"

def fnum(s, d=0.0):
    try:
        return float(s)
    except (TypeError, ValueError):
        return d

rows = []
with open(JURNAL, encoding="utf-8") as f:
    for r in csv.reader(f):
        if len(r) > 6 and r[4] in ("BUY", "SELL") and fnum(r[0]) >= START_TS:
            rows.append(r)
rows.sort(key=lambda r: float(r[0]))

# --- phantom screen (satu arah; SELL murah = sah) ---
px_hist = defaultdict(list)
suspect = set()
for r in rows:
    if r[4] == "SELL":
        tok, px = r[1], fnum(r[5])
        h = px_hist[tok][-30:]
        if len(h) >= 3:
            med = statistics.median(h)
            if med > 0 and px > 3 * med:
                suspect.add((tok, r[0]))
        px_hist[tok].append(px)

# --- pairing BUY->SELL (semantik sama dgn rekap resmi: setdefault, tanpa pop) ---
buys = {}
trades = []
for r in rows:
    tok = r[1]
    if r[4] == "BUY":
        buys.setdefault(tok, r)
    else:
        if (tok, r[0]) in suspect:
            continue
        b = buys.get(tok)
        trades.append({
            "tok": tok, "sym": r[2], "lane": r[3],
            "close_ts": float(r[0]),
            "entry_ts": float(b[0]) if b else None,
            "mcap": fnum(b[14]) if b else 0.0,
            "usd": fnum(r[6]),
        })

c_all = [t for t in trades if t["lane"] == "C_POSTPUMP" and t["entry_ts"] and t["entry_ts"] >= START_TS]
train = [t for t in c_all if t["entry_ts"] < SPLIT_TS]
oos   = [t for t in c_all if t["entry_ts"] >= SPLIT_TS]

def stats(sel, label):
    pn = [t["usd"] for t in sel]
    if not pn:
        print(f"    {label}: n=0")
        return
    w = [p for p in pn if p > 0]
    gl = abs(sum(p for p in pn if p < 0))
    pf = (sum(w) / gl) if gl else float("inf")
    print(f"    {label}: n={len(pn)} sum={sum(pn):+9.2f} WR={len(w)/len(pn)*100:3.0f}% PF={pf:.2f}")

print(f"Phantom terkarantina sejak 28/11: {len(suspect)}")
print(f"Total C closed (entry >= 28/11): n={len(c_all)}")
print("  TRAIN (entry 28/11 - 02/12 23:59):")
stats(train, "semua")
print("  OOS BLIND (entry >= 03/12 00:00):")
stats(oos, "semua")

print("  TRAIN eksplorasi mcap entry (kandidat V2, bukan keputusan):")
for thr in (1_000_000, 5_000_000):
    lo = [t for t in train if 0 < t["mcap"] < thr]
    hi = [t for t in train if t["mcap"] >= thr]
    stats(lo, f"  mcap< {thr:>9,}")
    stats(hi, f"  mcap>={thr:>9,}")

print("  Detail OOS (entry mcap dari baris BUY):")
for t in sorted(oos, key=lambda x: x["entry_ts"]):
    d = datetime.datetime.fromtimestamp(t["entry_ts"], WIB).strftime("%d/%m %H:%M")
    print(f"    {d} {t['sym']:<10} mcap={t['mcap']:>12,.0f} usd={t['usd']:+8.2f}")

# --- vonis V1 ---
net_oos = sum(t["usd"] for t in oos)
net_train = sum(t["usd"] for t in train)
print("  VONIS V1 (blok semua entry C):")
if net_oos <= 0 and net_train < 0:
    print(f"    PASS — TRAIN {net_train:+.2f} / OOS {net_oos:+.2f} (konsisten negatif, keduanya independen)")
elif net_oos > 0:
    print(f"    FAIL — OOS positif {net_oos:+.2f} padahal TRAIN {net_train:+.2f} -> arah berbalik, JANGAN pasang gate")
else:
    print(f"    n OOS terlalu kecil untuk vonis")
