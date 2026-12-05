# -*- coding: utf-8 -*-
# Probe 5: anatomi loss C_POSTPUMP + kandidat gate + OOS split-waktu (15/10)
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

SPLIT = 1793769600  # 2026-10-15 00:00 UTC kira-kira; hitung ulang presisi di bawah
SPLIT = time.mktime(time.strptime("2026-10-15", "%Y-%m-%d"))

with open(os.path.join(LOGS, "regime_journal.csv"), encoding="utf-8") as fh:
    rows = list(csv.DictReader(fh))

# ---- kumpulkan BUY context per token (C_POSTPUMP) & SELL rows C_POSTPUMP ----
buy_ctx = {}
for r in rows:
    if r["event_kind"] == "BUY" and r["regime"] == "C_POSTPUMP":
        tok = r["token"]
        cur = buy_ctx.get(tok)
        t = f(r["ts"], 0)
        if cur is None or t > cur["ts"]:
            buy_ctx[tok] = {
                "ts": t, "price": f(r["price"]), "usd": f(r["usd"], 0), "msg": r["msg"] or "",
                "mcap": f(r["mcap_usd"]), "vol_ratio": f(r["vol_ratio"]),
                "holders_delta": f(r["holders_delta"]), "retrace": f(r["retrace_pct"]),
                "lower_highs": f(r["lower_high_count"]), "absorb": f(r["absorb_bars"]),
            }

trades = []
for r in rows:
    if r["event_kind"] != "SELL" or r["regime"] != "C_POSTPUMP":
        continue
    out = f(r["outcome_pct"])
    if out is None:
        continue
    tok = r["token"]
    b = buy_ctx.get(tok, {})
    trades.append({
        "ts": f(r["ts"], 0), "tok": tok[:10], "sym": r["symbol"], "out": out,
        "pnl": f(r["usd"], 0), "mfe": f(r["mfe_pct"]), "bars_mfe": f(r["bars_to_mfe"]),
        "exit_reason": (r["exit_reason"] or "")[:22],
        "b_ts": b.get("ts"), "b_price": b.get("price"), "b_usd": b.get("usd"),
        "mcap": b.get("mcap"), "volr": b.get("vol_ratio"), "hd": b.get("holders_delta"),
        "retrace": b.get("retrace"), "lhs": b.get("lower_highs"), "msg": (b.get("msg") or "")[:60],
        "hold_h": ((f(r["ts"], 0) - b["ts"]) / 3600) if b.get("ts") else None,
    })

def vstat(tr, label):
    if not tr:
        p(f"  {label}: kosong"); return None
    outs = [t["out"] for t in tr]
    wins = [o for o in outs if o > 0]; losses = [o for o in outs if o <= 0]
    gp = sum(w for w in wins); gl = abs(sum(losses))
    pf = (gp/gl) if gl > 0 else float("inf")
    wr = 100*len(wins)/len(outs)
    p(f"  {label}: n={len(outs)} WR={wr:.0f}% PF={pf:.2f} Σpnl%={sum(outs):+.0f} avg={sum(outs)/len(outs):+.2f}%")
    return {"n": len(outs), "wr": wr, "pf": pf, "sum": sum(outs)}

C = [t for t in trades]
p("== C_POSTPUMP closed: n =", len(C), "| rentang exit:", ts2str(min(t['ts'] for t in C)), "→", ts2str(max(t['ts'] for t in C)))
train = [t for t in C if t["ts"] < SPLIT]
oos = [t for t in C if t["ts"] >= SPLIT]
p(f"split 15/10: TRAIN n={len(train)} | OOS n={len(oos)}")
vstat(train, "TRAIN")
vstat(oos, "OOS ")

# ---- exit reason mix ----
p("")
p("-- exit_reason mix (TRAIN | OOS):")
for lab, grp in (("TRAIN", train), ("OOS", oos)):
    er = defaultdict(list)
    for t in grp: er[t["exit_reason"] or "?"].append(t)
    for k in sorted(er, key=lambda k: -len(er[k])):
        vstat(er[k], f"  [{lab}] {k}")

# ---- MFE: berapa % pernah >= +10% (bisa di-TP) tapi outcome < 10 ----
p("")
p("-- MFE analysis:")
for lab, grp in (("TRAIN", train), ("OOS", oos)):
    gm = [t for t in grp if t["mfe"] is not None]
    hi = [t for t in gm if t["mfe"] >= 10]
    hi_but_lose = [t for t in hi if t["out"] < 10]
    gave = sum((min(t["mfe"], 15) - t["out"]) for t in hi_but_lose)
    p(f"  [{lab}] mfe>=10%: {len(hi)}/{len(gm)} | dari itu outcome<10 (gain bocor): {len(hi_but_lose)} | give-back total {gave:+.0f}pp")
    nomfe = [t for t in gm if t["mfe"] < 5]
    vstat(nomfe, f"  [{lab}] mfe<5% (never-went): ")

# ---- feature buckets (TRAIN utk pilih threshold, OOS utk validasi) ----
p("")
p("-- bucket fitur entry:")
def bucketize(grp, key, edges, fmt):
    for lab, grp2 in (("TRAIN", train), ("OOS", oos)):
        lines = []
        for i, (lo, hi) in enumerate(zip(edges[:-1], edges[1:])):
            b = [t for t in grp2 if t[key] is not None and lo <= t[key] < hi]
            nm = fmt(lo, hi)
            r = vstat(b, f"  [{lab}] {nm} ")
        b = [t for t in grp2 if t[key] is None]
        if b: p(f"  [{lab}] {nm.split('<')[0]}N/A: n={len(b)}")

p("  mcap entry (USD):")
for lab, grp in (("TRAIN", train), ("OOS", oos)):
    edges = [(0, 1e5), (1e5, 1e6), (1e6, 1e7), (1e7, 1e8), (1e8, 1e12)]
    for lo, hi in edges:
        b = [t for t in grp if t["mcap"] is not None and lo <= t["mcap"] < hi]
        vstat(b, f"  [{lab}] mcap {lo:.0e}-{hi:.0e}".replace("e+0", "e").replace("e+00", "e"))
    b = [t for t in grp if t["mcap"] is None]
    p(f"  [{lab}] mcap N/A: n={len(b)}")

p("  vol_ratio entry:")
for lab, grp in (("TRAIN", train), ("OOS", oos)):
    for lo, hi, nm in ((0, 0.7, "<0.7"), (0.7, 1.0, "0.7-1.0"), (1.0, 1.5, "1.0-1.5"), (1.5, 99, ">=1.5")):
        b = [t for t in grp if t["volr"] is not None and lo <= t["volr"] < hi]
        vstat(b, f"  [{lab}] volr {nm} ")
    b = [t for t in grp if t["volr"] is None]
    p(f"  [{lab}] volr N/A: n={len(b)}")

p("  holders_delta entry:")
for lab, grp in (("TRAIN", train), ("OOS", oos)):
    for lo, hi, nm in ((-1e9, 0, "<0"), (0, 1, "=0"), (1, 31, "1-30"), (31, 1e9, ">30")):
        b = [t for t in grp if t["hd"] is not None and lo <= t["hd"] < hi]
        vstat(b, f"  [{lab}] hd {nm} ")
    b = [t for t in grp if t["hd"] is None]
    p(f"  [{lab}] hd N/A: n={len(b)}")

p("  retrace_pct entry:")
for lab, grp in (("TRAIN", train), ("OOS", oos)):
    for lo, hi, nm in ((-1e9, 0, "<0"), (0, 5, "0-5"), (5, 10, "5-10"), (10, 15, "10-15"), (15, 1e9, ">=15")):
        b = [t for t in grp if t["retrace"] is not None and lo <= t["retrace"] < hi]
        vstat(b, f"  [{lab}] retr {nm} ")
    b = [t for t in grp if t["retrace"] is None]
    p(f"  [{lab}] retr N/A: n={len(b)}")

# ---- hold time ----
p("  hold hours:")
for lab, grp in (("TRAIN", train), ("OOS", oos)):
    hh = [t for t in grp if t["hold_h"] is not None]
    for lo, hi, nm in ((0, 12, "<12j"), (12, 48, "12-48j"), (48, 168, "2-7d"), (168, 1e9, ">7d")):
        b = [t for t in hh if lo <= t["hold_h"] < hi]
        vstat(b, f"  [{lab}] hold {nm} ")

# ---- worst 10 OOS + worst 10 TRAIN ----
p("")
p("-- WORST10 TRAIN:")
for t in sorted(train, key=lambda t: t["out"])[:10]:
    p(f"  {ts2str(t['ts'])} {t['sym'][:12]:12} {t['out']:+7.1f}% mfe={t['mfe']} mcap={t['mcap']} volr={t['volr']} hd={t['hd']} retr={t['retrace']} | {t['msg'][:48]}")
p("-- WORST10 OOS:")
for t in sorted(oos, key=lambda t: t["out"])[:10]:
    p(f"  {ts2str(t['ts'])} {t['sym'][:12]:12} {t['out']:+7.1f}% mfe={t['mfe']} mcap={t['mcap']} volr={t['volr']} hd={t['hd']} retr={t['retrace']} | {t['msg'][:48]}")
p("-- BEST5 OOS (apa yang menang):")
for t in sorted(oos, key=lambda t: -t["out"])[:5]:
    p(f"  {ts2str(t['ts'])} {t['sym'][:12]:12} {t['out']:+7.1f}% mfe={t['mfe']} mcap={t['mcap']} volr={t['volr']} hd={t['hd']} retr={t['retrace']} | {t['msg'][:48]}")

open("D:/bots/_konsol_perf5.txt", "w", encoding="utf-8").write("\n".join(OUT))
print("written", len(OUT))
