# -*- coding: utf-8 -*-
# Probe 6: simulasi gate C_POSTPUMP dgn split TRAIN(<=14/10)/OOS(>=15/10)
# Gate: A mcap>=100k | B cooldown re-entry 48h | C holders_delta>=0 | kombinasi
import csv, json, os, time
from collections import defaultdict

LOGS = "D:/bots/trenches-playbook-bot/logs"
OUT = []
def p(*a): OUT.append(" ".join(str(x) for x in a))
def ts2str(ts):
    try: return time.strftime("%d/%m %H:%M", time.localtime(float(ts)))
    except Exception: return str(ts)
def f(v, d=None):
    try: return float(str(v).strip())
    except Exception: return d

SPLIT = time.mktime(time.strptime("2026-10-15", "%Y-%m-%d"))

with open(os.path.join(LOGS, "regime_journal.csv"), encoding="utf-8") as fh:
    rows = list(csv.DictReader(fh))

buy_ctx = {}
for r in rows:
    if r["event_kind"] == "BUY" and r["regime"] == "C_POSTPUMP":
        tok = r["token"]; t = f(r["ts"], 0)
        cur = buy_ctx.get(tok)
        if cur is None or t > cur["ts"]:
            buy_ctx[tok] = {"ts": t, "mcap": f(r["mcap_usd"]), "hd": f(r["holders_delta"])}

trades = []
for r in rows:
    if r["event_kind"] != "SELL" or r["regime"] != "C_POSTPUMP": continue
    out = f(r["outcome_pct"])
    if out is None: continue
    b = buy_ctx.get(r["token"], {})
    trades.append({
        "tok": r["token"], "sym": r["symbol"], "out": out,
        "exit_ts": f(r["ts"], 0), "entry_ts": b.get("ts"),
        "mcap": b.get("mcap"), "hd": b.get("hd"),
    })
trades.sort(key=lambda t: (t["entry_ts"] or 0))

def metrics(sel):
    outs = [t["out"] for t in sel]
    if not outs:
        return "n=0"
    wins = [o for o in outs if o > 0]; losses = [o for o in outs if o <= 0]
    gl = abs(sum(losses))
    pf = (sum(wins)/gl) if gl > 0 else float("inf")
    return f"n={len(outs)} WR={100*len(wins)/len(outs):.0f}% PF={pf:.2f} Σ={sum(outs):+.0f}pp avg={sum(outs)/len(outs):+.2f}%"

def sim(gate_fn, label):
    # gate_fn(trade, last_exit_ts) -> True jika entry DIBLOKIR
    last_exit = {}
    kept, blocked = [], []
    for t in trades:
        if gate_fn(t, last_exit.get(t["tok"])):
            blocked.append(t)
        else:
            kept.append(t)
            last_exit[t["tok"]] = max(last_exit.get(t["tok"], 0), t["exit_ts"])
    tr_k = [t for t in kept if t["exit_ts"] < SPLIT]
    oo_k = [t for t in kept if t["exit_ts"] >= SPLIT]
    tr_b = [t for t in blocked if t["exit_ts"] < SPLIT]
    oo_b = [t for t in blocked if t["exit_ts"] >= SPLIT]
    p(f"-- {label}")
    p(f"   KEPT   TRAIN: {metrics(tr_k)}")
    p(f"   KEPT   OOS  : {metrics(oo_k)}")
    p(f"   blocked TRAIN: n={len(tr_b)} Σout={sum(t['out'] for t in tr_b):+.0f}pp")
    p(f"   blocked OOS  : n={len(oo_b)} Σout={sum(t['out'] for t in oo_b):+.0f}pp")
    return kept

# baseline
p("== BASELINE C_POSTPUMP ==")
tr = [t for t in trades if t["exit_ts"] < SPLIT]
oo = [t for t in trades if t["exit_ts"] >= SPLIT]
p(f"   TRAIN: {metrics(tr)}")
p(f"   OOS  : {metrics(oo)}")

# Gate A: mcap >= 100k
sim(lambda t, le: (t["mcap"] is not None and t["mcap"] < 1e5), "GATE A: mcap>=100k")
# Gate B: cooldown 48h per token
sim(lambda t, le: (le is not None and t["entry_ts"] is not None and t["entry_ts"] - le < 48*3600), "GATE B: no re-entry <48h")
# Gate B2: cooldown 7 hari
sim(lambda t, le: (le is not None and t["entry_ts"] is not None and t["entry_ts"] - le < 7*86400), "GATE B2: no re-entry <7d")
# Gate C: holders_delta >= 0
sim(lambda t, le: (t["hd"] is not None and t["hd"] < 0), "GATE C: holders_delta>=0")

# kombinasi A+B
last = {}
def combA_B(t, le_unused):
    return None  # placeholder
def sim_multi(gates, label):
    last_exit = {}
    kept, blocked = [], []
    for t in trades:
        le = last_exit.get(t["tok"])
        blk = False
        for g in gates:
            if g(t, le):
                blk = True; break
        if blk: blocked.append(t)
        else:
            kept.append(t)
            last_exit[t["tok"]] = max(last_exit.get(t["tok"], 0), t["exit_ts"])
    tr_k = [t for t in kept if t["exit_ts"] < SPLIT]
    oo_k = [t for t in kept if t["exit_ts"] >= SPLIT]
    p(f"-- {label}")
    p(f"   KEPT   TRAIN: {metrics(tr_k)}")
    p(f"   KEPT   OOS  : {metrics(oo_k)}")
    p(f"   blocked: TRAIN n={sum(1 for t in blocked if t['exit_ts']<SPLIT)} Σ={sum(t['out'] for t in blocked if t['exit_ts']<SPLIT):+.0f}pp | OOS n={sum(1 for t in blocked if t['exit_ts']>=SPLIT)} Σ={sum(t['out'] for t in blocked if t['exit_ts']>=SPLIT):+.0f}pp")

sim_multi([lambda t, le: (t["mcap"] is not None and t["mcap"] < 1e5),
           lambda t, le: (le is not None and t["entry_ts"] is not None and t["entry_ts"] - le < 48*3600)],
          "GATE A+B")
sim_multi([lambda t, le: (t["mcap"] is not None and t["mcap"] < 1e5),
           lambda t, le: (le is not None and t["entry_ts"] is not None and t["entry_ts"] - le < 7*86400),
           lambda t, le: (t["hd"] is not None and t["hd"] < 0)],
          "GATE A+B2+C")

# cek dampak ke pemenang besar (top5 all-time) di tiap gate
p("")
p("-- dampak ke TOP5 winner all-time:")
top5 = sorted(trades, key=lambda t: -t["out"])[:5]
for t in top5:
    reasons = []
    if t["mcap"] is not None and t["mcap"] < 1e5: reasons.append("A:mcap<100k")
    if t["hd"] is not None and t["hd"] < 0: reasons.append("C:hd<0")
    p(f"   {t['sym'][:12]:12} {t['out']:+7.1f}% exit={ts2str(t['exit_ts'])} mcap={t['mcap']} hd={t['hd']} -> {'BLOCK ' + ','.join(reasons) if reasons else 'lolos'}")

open("D:/bots/_konsol_perf6.txt", "w", encoding="utf-8").write("\n".join(OUT))
print("written", len(OUT))
