# K240d-debug — kenapa SELL 07/12 0x717d38 tak masuk rekap resmi + hd AMD[SM].
import csv, datetime, statistics
from collections import defaultdict

WIB = datetime.timezone(datetime.timedelta(hours=7))
START_TS = datetime.datetime(2026, 11, 28, tzinfo=WIB).timestamp()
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
                d = datetime.datetime.fromtimestamp(float(r[0]), WIB).strftime("%d/%H:%M")
                print(f"PHANTOM: {r[2]} {d} px={px} med30={med} rasio={px/med:.1f}x usd={r[6]}")
        px_hist[tok].append(px)
print(f"suspect total: {len(suspect)}")

print("\nEvent 0x717d38 (px & pairing):")
buys = {}
for r in rows:
    if "717d38" not in r[1]:
        continue
    d = datetime.datetime.fromtimestamp(float(r[0]), WIB).strftime("%d/%H:%M")
    if r[4] == "BUY":
        buys.setdefault(r[1], r)
        print(f"  {d} BUY  px={r[5]} usd={r[6]} mcap={r[14]} hd={r[9]}")
    else:
        used = (r[1], r[0]) in suspect
        print(f"  {d} SELL px={r[5]} usd={r[6]} out%={r[7]} phantom={used}")

print("\nEvent AMD[SM] (semua event_kind, sejak 28/11):")
with open(JURNAL, encoding="utf-8") as f:
    for r in csv.reader(f):
        if len(r) > 14 and r[2] == "AMD[SM]" and fnum(r[0]) >= START_TS and r[4] in ("BUY", "SELL"):
            d = datetime.datetime.fromtimestamp(float(r[0]), WIB).strftime("%d/%H:%M")
            print(f"  {d} {r[4]} px={r[5]} usd={r[6]} out%={r[7]} hd={r[9]} mcap={r[14]} lane={r[3]}")

print("\nC events hari ini (07/12):")
for r in rows:
    if r[3] == "C_POSTPUMP" and datetime.datetime.fromtimestamp(float(r[0]), WIB).day == 7:
        d = datetime.datetime.fromtimestamp(float(r[0]), WIB).strftime("%H:%M")
        print(f"  {d} {r[4]} {r[2]} px={r[5]} usd={r[6]} hd={r[9]} mcap={r[14]}")
