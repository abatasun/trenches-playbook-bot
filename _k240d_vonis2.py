# K240d-vonis2 — F2 hd>0 dengan pairing RESMI (setdefault, phantom screen), meta K240.
import csv, datetime, statistics
from collections import defaultdict

WIB = datetime.timezone(datetime.timedelta(hours=7))
START_TS = datetime.datetime(2026, 11, 28, tzinfo=WIB).timestamp()
SPLIT_TS = datetime.datetime(2026, 12, 3, tzinfo=WIB).timestamp()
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
            "entry_ts": float(b[0]) if b else None,
            "hd": fnum(b[9], None) if b else None,
            "usd": fnum(r[6]),
        })

c_all = [t for t in trades if t["lane"] == "C_POSTPUMP" and t["entry_ts"] and t["entry_ts"] >= START_TS]
train = [t for t in c_all if t["entry_ts"] < SPLIT_TS]
oos = [t for t in c_all if t["entry_ts"] >= SPLIT_TS]

def ev(sel, name, fn):
    kept = [t for t in sel if t["hd"] is not None and fn(t["hd"])]
    block = [t for t in sel if not (t["hd"] is not None and fn(t["hd"]))]
    bk = sum(t["usd"] for t in block)
    resc = sum(t["usd"] for t in block if t["usd"] > 0)
    ok = bk <= -20 and resc <= 0.5 * abs(bk)
    print(f"  {name:<12} {name2(sp)}blocked={bk:+8.2f} (n={len(block)}) rescued={resc:+7.2f} ({(resc/abs(bk)*100 if bk else 0):3.0f}%) kept={sum(t['usd'] for t in kept):+8.2f} (n={len(kept)}) -> {'LOLOS' if ok else 'GUGUR'}")
    return block

def sp(x):
    return f"TRAIN|OOS"

for label, sel in (("TRAIN", train), ("OOS", oos)):
    base = sum(t["usd"] for t in sel)
    print(f"{label}: n={len(sel)} base={base:+.2f}")
    for name, fn in (("F2 hd>0", lambda h: h > 0), ("F2t hd>=25", lambda h: h >= 25)):
        kept = [t for t in sel if t["hd"] is not None and fn(t["hd"])]
        block = [t for t in sel if not (t["hd"] is not None and fn(t["hd"]))]
        bk = sum(t["usd"] for t in block)
        resc = sum(t["usd"] for t in block if t["usd"] > 0)
        ok = bk <= -20 and resc <= 0.5 * abs(bk)
        d = datetime.timedelta()
        print(f"  {name:<11} blocked={bk:+8.2f}(n={len(block)}) rescued={resc:+7.2f}({(resc/abs(bk)*100 if bk else 0):3.0f}%) kept={sum(t['usd'] for t in kept):+8.2f}(n={len(kept)}) -> {'LOLOS' if ok else 'GUGUR'}")
        if label == "OOS":
            for t in sorted(block, key=lambda x: x["usd"]):
                if t["usd"] < -1 or t["usd"] > 1:
                    dd = datetime.datetime.fromtimestamp(t["entry_ts"], WIB).strftime("%d/%H:%M")
                    print(f"      blok: {dd} {t['sym']:<10} hd={t['hd']} usd={t['usd']:+8.2f}")

# Yang LOLOS F2 tapi tetap rugi besar (bukti gate buta thd loser besar)
print("\nOOS: loser >= $40 yang DILEWATKAN F2 (hd>0 -> gate tak memblok):")
for t in oos:
    if t["usd"] <= -40 and t["hd"] is not None and t["hd"] > 0:
        dd = datetime.datetime.fromtimestamp(t["entry_ts"], WIB).strftime("%d/%H:%M")
        print(f"  {dd} {t['sym']:<10} hd={t['hd']} usd={t['usd']:+8.2f}")
