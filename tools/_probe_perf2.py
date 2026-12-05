# -*- coding: utf-8 -*-
# Probe 2: analisis regime_journal.csv (engine regime RH 4663) + snapshot open + liveness
import csv, json, os, re, time

ROOT = "D:/bots/trenches-playbook-bot"
LOGS = os.path.join(ROOT, "logs")
OUT = []
def p(*a): OUT.append(" ".join(str(x) for x in a))
def ts2str(ts):
    try: return time.strftime("%d/%m %H:%M", time.localtime(float(ts)))
    except Exception: return str(ts)
def fnum(v):
    try: return float(str(v).replace(",", "").replace("$", "").replace("%", ""))
    except Exception: return None

fp = os.path.join(LOGS, "regime_journal.csv")
with open(fp, encoding="utf-8") as f:
    rows = list(csv.DictReader(f))
p("== regime_journal.csv ==")
p("baris:", len(rows))
if rows:
    p("kolom:", list(rows[0].keys()))
    # sample dulu
    p("-- 3 baris pertama:")
    for r in rows[:3]:
        p("  ", json.dumps(r)[:400])
    p("-- 3 baris terakhir:")
    for r in rows[-3:]:
        p("  ", json.dumps(r)[:400])

open("D:/bots/_konsol_perf2.txt", "w", encoding="utf-8").write("\n".join(OUT))
print("written")
