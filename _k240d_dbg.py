import csv
toks = set()
with open(r"D:\bots\trenches-playbook-bot\logs\regime_journal.csv", encoding="utf-8") as f:
    for r in csv.reader(f):
        if len(r) > 33 and r[3] == "C_POSTPUMP" and r[4] in ("BUY", "SELL"):
            toks.add((r[1], r[2]))
print("n C tokens:", len(toks))
for t, s in sorted(toks):
    if "717d38" in t or "717d38" in (s or ""):
        print(repr(t), repr(s))
