# -*- coding: utf-8 -*-
# Probe 3: agregasi kinerja engine regime RH 4663 dari regime_journal.csv + state
import csv, json, os, re, time
from collections import defaultdict, Counter

ROOT = "D:/bots/trenches-playbook-bot"
LOGS = os.path.join(ROOT, "logs")
OUT = []
def p(*a): OUT.append(" ".join(str(x) for x in a))
def ts2str(ts):
    try: return time.strftime("%d/%m %H:%M", time.localtime(float(ts)))
    except Exception: return str(ts)
def f(v, d=None):
    try: return float(str(v).strip())
    except Exception: return d

NOW = time.time()
fp = os.path.join(LOGS, "regime_journal.csv")
with open(fp, encoding="utf-8") as fh:
    rows = list(csv.DictReader(fh))
p("== REGIME ENGINE RH 4663 (regime_journal.csv) ==")
p("total baris:", len(rows), "| rentang:", ts2str(rows[0]["ts"]), "→", ts2str(rows[-1]["ts"]))

kinds = Counter(r["event_kind"] for r in rows)
p("event kinds:", dict(kinds))

# ---- SELL rows = closed trades ----
sells = [r for r in rows if r["event_kind"] == "SELL" and f(r["outcome_pct"]) is not None]
p("")
p("-- CLOSED TRADES (SELL dgn outcome_pct): n =", len(sells))

def stats(trades, label):
    if not trades:
        p(f"  {label}: kosong")
        return
    outs = [f(t["outcome_pct"]) for t in trades]
    wins = [o for o in outs if o > 0]
    losses = [o for o in outs if o <= 0]
    wr = 100.0 * len(wins) / len(outs)
    gp = sum(wins); gl = abs(sum(losses))
    pf = (gp / gl) if gl > 0 else float("inf")
    usd = [f(t["usd"], 0) for t in trades]
    avg = sum(outs) / len(outs)
    worst = min(outs); best = max(outs)
    p(f"  {label}: n={len(outs)} WR={wr:.0f}% PF={pf:.2f} avg={avg:+.2f}% "
      f"best={best:+.1f}% worst={worst:+.1f}% Σpnl_usd={sum(usd):+.2f}")
    # ex-top3 concentration
    outs_sorted = sorted(outs, reverse=True)
    ex3 = [o for o in outs if o not in outs_sorted[:3]]
    if ex3:
        w3 = [o for o in ex3 if o > 0]; l3 = [o for o in ex3 if o <= 0]
        pf3 = (sum(w3) / abs(sum(l3))) if l3 and sum(l3) != 0 else float("inf")
        p(f"    ex-top3: n={len(ex3)} WR={100*len(w3)/len(ex3):.0f}% PF={pf3:.2f}")
    # bucket
    b = Counter()
    for o in outs:
        if o > 50: b[">+50%"] += 1
        elif o > 10: b["+10..50"] += 1
        elif o > 0: b["+0..10"] += 1
        elif o > -10: b["-0..10"] += 1
        elif o > -30: b["-10..30"] += 1
        else: b["<-30%"] += 1
    p("    bucket:", dict(b))

stats(sells, "ALL-TIME (31/08→hari ini)")

# windows
w7 = [t for t in sells if NOW - f(t["ts"]) <= 7*86400]
w30 = [t for t in sells if NOW - f(t["ts"]) <= 30*86400]
stats(w30, "30 HARI")
stats(w7, "7 HARI")

# per regime (all-time, hanya regime dgn n>=3)
byreg = defaultdict(list)
for t in sells:
    byreg[t["regime"]].append(t)
p("  -- per regime (all-time, n>=3):")
for reg, ts in sorted(byreg.items(), key=lambda kv: -len(kv[1])):
    if len(ts) >= 3:
        stats(ts, f"  {reg}")

# per bulan
bymo = defaultdict(list)
for t in sells:
    bymo[time.strftime("%Y-%m", time.localtime(f(t["ts"])))].append(t)
p("  -- per bulan:")
for mo in sorted(bymo):
    stats(bymo[mo], f"  {mo}")

# top 5 win / top 5 loss all-time
p("  -- TOP5 WIN:")
for t in sorted(sells, key=lambda t: -f(t["outcome_pct"]))[:5]:
    p(f"    {ts2str(t['ts'])} {t['symbol'][:12]} {t['regime'][:12]} {f(t['outcome_pct']):+.1f}% usd={t['usd']} exit={t['exit_reason'][:30]}")
p("  -- TOP5 LOSS:")
for t in sorted(sells, key=lambda t: f(t["outcome_pct"]))[:5]:
    p(f"    {ts2str(t['ts'])} {t['symbol'][:12]} {t['regime'][:12]} {f(t['outcome_pct']):+.1f}% usd={t['usd']} exit={t['exit_reason'][:30]}")

# exit reason mix (30d)
p("  -- exit_reason mix 30d:")
erm = Counter((t["exit_reason"] or "?")[:28] for t in w30)
for k, v in erm.most_common(10):
    p(f"    {v:3d}  {k}")

# ---- BUY & entry activity (PACE) ----
buys = [r for r in rows if r["event_kind"] == "BUY"]
b7 = [t for t in buys if NOW - f(t["ts"]) <= 7*86400]
p("")
p(f"-- PACE: BUY all={len(buys)} | 30d={sum(1 for t in buys if NOW-f(t['ts'])<=30*86400)} | 7d={len(b7)}")
if buys:
    p("   BUY terakhir:", ts2str(buys[-1]["ts"]), "(%.1f jam lalu)" % ((NOW - f(buys[-1]['ts']))/3600), buys[-1]["symbol"], buys[-1]["regime"])
# skip reasons 7d
skips = [r for r in rows if r["event_kind"] == "NOTE" and "SKIP entry" in (r["msg"] or "") and NOW - f(r["ts"]) <= 7*86400]
def skipcat(m):
    m = m.split(": ", 1)[-1]
    m = re.sub(r"[\d.]+", "N", m)
    return m[:48]
sk = Counter(skipcat(r["msg"]) for r in skips)
p(f"-- SKIP entry 7d: {len(skips)} baris, top kategori:")
for k, v in sk.most_common(8):
    p(f"    {v:4d}  {k}")

# ---- state & equity ----
p("")
p("== STATE ==")
rs = os.path.join(LOGS, "regime_state")
if os.path.isdir(rs):
    for fn in sorted(os.listdir(rs)):
        fp2 = os.path.join(rs, fn)
        if fn.endswith(".json"):
            try:
                st = json.load(open(fp2, encoding="utf-8"))
                p(f"  {fn}: {json.dumps(st)[:300]}")
            except Exception as e:
                p(f"  {fn}: parse err {e}")
        else:
            p(f"  {fn}: mtime {ts2str(os.path.getmtime(fp2))}")

# open positions snapshot freshness + full
fp3 = os.path.join(LOGS, "open_positions_snapshot.csv")
if os.path.exists(fp3):
    p("")
    p("== OPEN POSITIONS (snapshot mtime %s) ==" % ts2str(os.path.getmtime(fp3)))
    with open(fp3, encoding="utf-8") as fh:
        op = list(csv.DictReader(fh))
    tot_mkt = 0.0; tot_entry = 0.0
    for o in op:
        e = f(o["entry"]); n = f(o["now"])
        if e and n:
            tot_entry += e  # unit-less proxy; real usd di kolom lain kalau ada
    p("  baris:", len(op))
    for o in op:
        p(f"    {o['symbol'][:10]} {o['regime'][:11]} entry={o['entry']} now={o['now']} pnl={o['pnl_pct']}% hold={o['hold_bars']}/{o['max_hold_bars']} bar, style={o['exit_style']}")
    pnls = [f(o["pnl_pct"]) for o in op if f(o["pnl_pct"]) is not None]
    if pnls:
        p(f"  open n={len(pnls)} avg_pnl={sum(pnls)/len(pnls):+.2f}% worst={min(pnls):+.2f}% best={max(pnls):+.2f}%")

# regime_live.log liveness
fp4 = os.path.join(LOGS, "regime_live.log")
p("")
p("== regime_live.log mtime:", ts2str(os.path.getmtime(fp4)), "(%.1f jam lalu)" % ((NOW-os.path.getmtime(fp4))/3600))
open("D:/bots/_konsol_perf3.txt", "w", encoding="utf-8").write("\n".join(OUT))
print("written", len(OUT))
