# -*- coding: utf-8 -*-
# Probe read-only: kinerja paper Robinhood (4663) + Solana dari jurnal trenches-playbook-bot
import csv, json, os, re, glob, time

ROOT = "D:/bots/trenches-playbook-bot"
LOGS = os.path.join(ROOT, "logs")
OUT = []

def p(*a):
    OUT.append(" ".join(str(x) for x in a))

def num(v):
    m = re.findall(r'-?\d+\.?\d*', str(v).replace(',', ''))
    return float(m[0]) if m else None

# ---------- 1) Robinhood live_journal_robinhood.csv ----------
p("== ROBINHOOD (live_journal_robinhood.csv) ==")
path_rh = os.path.join(LOGS, "live_journal_robinhood.csv")
rows = []
with open(path_rh, encoding="utf-8") as f:
    for r in csv.DictReader(f):
        rows.append(r)
p("baris jurnal:", len(rows))
kinds = {}
for r in rows:
    kinds[r["kind"]] = kinds.get(r["kind"], 0) + 1
p("kinds:", kinds)
def ts2str(ts):
    try:
        return time.strftime("%d/%m %H:%M", time.localtime(int(float(ts))))
    except Exception:
        return str(ts)
buys = [r for r in rows if r["kind"].startswith("BUY")]
sells = [r for r in rows if r["kind"].startswith("SELL") or r["kind"] in ("CLOSE",)]
p("")
p("-- detail baris (waktu lokal):")
for r in rows:
    p(" ", ts2str(r["ts"]), r["kind"][:12].ljust(12), (r["token"][:12] + "...").ljust(16),
      "px=" + r["price"][:9], "usd=" + r["usd"], "msg=" + r["msg"][:60])
p("")
p("-- state per token (live_state_robinhood):")
tot_cost = 0.0
tot_mkt = 0.0
open_pos = []
for fp in sorted(glob.glob(os.path.join(LOGS, "live_state_robinhood", "*.json"))):
    try:
        st = json.load(open(fp, encoding="utf-8"))
    except Exception as e:
        p("  parse fail", os.path.basename(fp), e)
        continue
    tok = os.path.basename(fp).replace(".json", "")
    keys = set(st.keys())
    cost = st.get("cost_usd") or st.get("invested_usd") or st.get("entry_usd") or 0
    units = st.get("units") or st.get("tokens") or 0
    cur = st.get("last_price") or st.get("current_price") or st.get("price") or 0
    if isinstance(cost, (int, float)) and isinstance(units, (int, float)):
        mkt = units * cur if cur else None
        tot_cost += cost
        if mkt:
            tot_mkt += mkt
        if cost > 0:
            open_pos.append((tok[:14], cost, units, cur, mkt, keys))
p("posisi terbuka terdeteksi:", len(open_pos))
for tok, cost, units, cur, mkt, keys in open_pos:
    pnl = (mkt - cost) if mkt else None
    p("  ", tok, "cost=$%.2f" % cost, "units=%.4f" % units, "px=%s" % cur, "mkt=%s" % ("$%.2f" % mkt if mkt else "?"), "pnl=%s" % ("$%.2f" % pnl if pnl is not None else "?"))
p("TOTAL cost open: $%.2f | mkt: $%.2f" % (tot_cost, tot_mkt))

# ---------- 2) Solana live_journal.csv ----------
p("")
p("== SOLANA (live_journal.csv) ==")
path_sol = os.path.join(LOGS, "live_journal.csv")
rows_s = []
with open(path_sol, encoding="utf-8") as f:
    for r in csv.DictReader(f):
        rows_s.append(r)
p("baris jurnal:", len(rows_s))
kinds_s = {}
for r in rows_s:
    kinds_s[r["kind"]] = kinds_s.get(r["kind"], 0) + 1
p("kinds:", kinds_s)
p("")
p("-- detail baris (waktu lokal):")
for r in rows_s:
    p(" ", ts2str(r["ts"]), r["kind"][:12].ljust(12), (r["token"][:12] + "...").ljust(16),
      "px=" + r["price"][:9], "usd=" + r["usd"], "msg=" + r["msg"][:60])
p("")
p("-- state per token (live_state):")
tot_cost_s = 0.0
tot_mkt_s = 0.0
open_s = []
for fp in sorted(glob.glob(os.path.join(LOGS, "live_state", "*.json"))):
    try:
        st = json.load(open(fp, encoding="utf-8"))
    except Exception as e:
        p("  parse fail", os.path.basename(fp), e)
        continue
    tok = os.path.basename(fp).replace(".json", "")
    cost = st.get("cost_usd") or st.get("invested_usd") or st.get("entry_usd") or 0
    units = st.get("units") or st.get("tokens") or 0
    cur = st.get("last_price") or st.get("current_price") or st.get("price") or 0
    if isinstance(cost, (int, float)) and isinstance(units, (int, float)):
        mkt = units * cur if cur else None
        tot_cost_s += cost
        if mkt:
            tot_mkt_s += mkt
        if cost > 0:
            open_s.append((tok[:14], cost, units, cur, mkt))
p("posisi terbuka terdeteksi:", len(open_s))
for tok, cost, units, cur, mkt in open_s:
    pnl = (mkt - cost) if mkt else None
    p("  ", tok, "cost=$%.2f" % cost, "units=%.4f" % units, "px=%s" % cur, "mkt=%s" % ("$%.2f" % mkt if mkt else "?"), "pnl=%s" % ("$%.2f" % pnl if pnl is not None else "?"))
p("TOTAL cost open: $%.2f | mkt: $%.2f" % (tot_cost_s, tot_mkt_s))

# ---------- 3) Liveness ----------
p("")
p("== LIVENESS ==")
for lf in ["live_paper_robinhood.log", "live_paper_solana.log"]:
    fp = os.path.join(LOGS, lf)
    if os.path.exists(fp):
        mtime = os.path.getmtime(fp)
        age_h = (time.time() - mtime) / 3600
        p(" ", lf, "mtime", ts2str(mtime), "(%.1f jam lalu)" % age_h, "size", os.path.getsize(fp))
    else:
        p(" ", lf, "TIDAK ADA")

open("D:/bots/_konsol_perf_rh_sol.txt", "w", encoding="utf-8").write("\n".join(OUT))
print("written", len(OUT), "lines")
