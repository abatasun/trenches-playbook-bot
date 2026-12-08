# -*- coding: utf-8 -*-
# (b) Re-derive gate hd<=0 PER-REGIME (scope all-regime, beda dgn vonis K240d C-only)
# Metode K240d-style: blocked (rugy yg dihindari) vs kept (yang tersisa), split-waktu 50/50
import csv, os, sys
from datetime import datetime, timezone, timedelta
sys.path.insert(0, "D:/bots/trenches-playbook-bot/tools")
import journal_sidecar as js

REPO = "D:/bots/trenches-playbook-bot"
J = os.path.join(REPO, "logs", "regime_journal.csv")
WIB = timezone(timedelta(hours=7))
NOW = datetime(2026, 12, 9, 6, 0, tzinfo=WIB)
corr = js.load_corrections()

def f(x):
    try:
        v = float(x)
        return v if v == v else None
    except Exception:
        return None

rows, buy_by_tok = [], {}
with open(J, encoding="utf-8", newline="") as fh:
    for r in csv.DictReader(fh):
        try:
            ts = int(float(r["ts"]))
        except Exception:
            continue
        if r["event_kind"] == "BUY":
            b = {"tok": r["token"][:16].lower(), "ts": ts, "reg": r["regime"],
                 "hd": f(r["holders_delta"]), "vr": f(r["vol_ratio"]),
                 "mcap": f(r["mcap_usd"]),
                 "age_d": (NOW - datetime.fromtimestamp(ts, WIB)).total_seconds() / 86400.0}
            rows.append(b)
            buy_by_tok.setdefault(b["tok"], []).append(b)
        elif r["event_kind"] == "SELL":
            try:
                usd_w = float(r["usd"] or 0.0)
            except Exception:
                continue
            sus = abs(usd_w) >= 400 or "intra-bar" in (r.get("msg") or "")
            if sus:
                continue
            rows.append({"tok": r["token"][:16].lower(), "ts": ts, "kind": "SELL",
                         "usd_eff": js.usd_real(corr, ts, r["token"], usd_w),
                         "age_d": (NOW - datetime.fromtimestamp(ts, WIB)).total_seconds() / 86400.0})

closes = []
for r in rows:
    if r.get("kind") != "SELL":
        continue
    bs = [b for b in buy_by_tok.get(r["tok"], []) if b["ts"] < r["ts"]]
    if not bs:
        continue
    closes.append({**r, "buy": bs[-1]})

closes.sort(key=lambda c: c["ts"])
half = len(closes) // 2
ERAS = [("TRAIN", closes[:half]), ("OOS", closes[half:])]

def perf(grp):
    if not grp:
        return "n=0"
    w = [c for c in grp if c["usd_eff"] > 0]
    g = sum(c["usd_eff"] for c in w)
    l = -sum(c["usd_eff"] for c in grp if c["usd_eff"] < 0)
    pf = (g / l) if l > 0 else float("inf")
    return f"n={len(grp)} WR={100*len(w)/len(grp):.0f}% PF={pf:.2f} S={g-l:+.0f}"

regs = sorted({c["buy"]["reg"] for c in closes})
print(f"close total={len(closes)} | regime: {', '.join(regs)}")
print("\n=== GATE hd<=0 PER-REGIME (blocked=dielakkan, kept=yang lolos) ===")
print("=== VARIAN: hd<=0 | kombinasi dgn vr<1 ===")
for reg in regs + ["SEMUA"]:
    grp_r = [c for c in closes if reg == "SEMUA" or c["buy"]["reg"] == reg]
    if len(grp_r) < 10:
        print(f"\n[{reg}] n={len(grp_r)} <10 -> skip")
        continue
    for gname, gfn in [("hd<=0", lambda c: c["buy"]["hd"] is not None and c["buy"]["hd"] <= 0),
                       ("hd<=0|vr<1", lambda c: (c["buy"]["hd"] is not None and c["buy"]["hd"] <= 0) or (c["buy"]["vr"] is not None and c["buy"]["vr"] < 1.0))]:
        line = [f"\n[{reg}] GATE {gname}"]
        for lab, era in ERAS:
            er = [c for c in era if reg == "SEMUA" or c["buy"]["reg"] == reg]
            blocked = [c for c in er if gfn(c)]
            kept = [c for c in er if not gfn(c)]
            line.append(f"  {lab}: blokir {perf(blocked)} | lolos {perf(kept)}")
        print("\n".join(line))

# coverage hd era live
hd_v = hd_n = 0
for b in rows:
    if b.get("kind") is None and b["age_d"] < 6:
        if b["hd"] is None:
            hd_n += 1
        else:
            hd_v += 1
print(f"\ncoverage hd BUY era live: ada={hd_v} kosong={hd_n}")
print("DONE")
