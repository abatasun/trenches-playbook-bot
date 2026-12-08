# -*- coding: utf-8 -*-
# Probe GABUNGAN fitur on-chain (entry × exit) -> aturan kombi, uji TRAIN/OOS split-waktu 50/50
import csv, os, sys, json
from datetime import datetime, timezone, timedelta
sys.path.insert(0, "D:/bots/trenches-playbook-bot/tools")
import journal_sidecar as js

REPO = "D:/bots/trenches-playbook-bot"
J = os.path.join(REPO, "logs", "regime_journal.csv")
SH = os.path.join(REPO, "logs", "regime_shadow_exit.jsonl")
WIB = timezone(timedelta(hours=7))
NOW = datetime(2026, 12, 9, 5, 0, tzinfo=WIB)
corr = js.load_corrections()

def f(x):
    try:
        v = float(x)
        return v if v == v else None
    except Exception:
        return None

rows = []
hdr = None
with open(J, encoding="utf-8", newline="") as fh:
    rd = csv.DictReader(fh)
    hdr = rd.fieldnames
    for r in rd:
        try:
            ts = int(float(r["ts"]))
        except Exception:
            continue
        dt = datetime.fromtimestamp(ts, WIB)
        age_d = (NOW - dt).total_seconds() / 86400.0
        if r["event_kind"] == "BUY":
            rows.append({"kind": "BUY", "ts": ts, "tok": r["token"][:16].lower(),
                         "reg": r["regime"], "hd": f(r["holders_delta"]),
                         "vr": f(r["vol_ratio"]), "mcap": f(r["mcap_usd"]),
                         "lot": f(r.get("usd")), "age_d": age_d})
        elif r["event_kind"] == "SELL":
            try:
                usd_w = float(r["usd"] or 0.0)
            except Exception:
                continue
            sus = abs(usd_w) >= 400 or "intra-bar" in (r.get("msg") or "")
            usd_eff = js.usd_real(corr, ts, r["token"], usd_w)
            rows.append({"kind": "SELL", "ts": ts, "tok": r["token"][:16].lower(),
                         "reg": r["regime"], "usd_w": usd_w, "usd_eff": usd_eff, "sus": sus,
                         "liq_exit": f(r["liq_ratio_exit"]), "he": f(r["holders_at_exit"]),
                         "out_pct": f(r.get("outcome_pct")),
                         "reason": (r.get("exit_reason") or r.get("reason") or "")[:60],
                         "age_d": age_d})

buy_by_tok = {}
for r in rows:
    if r["kind"] == "BUY":
        buy_by_tok.setdefault(r["tok"], []).append(r)

closes = []
for r in rows:
    if r["kind"] != "SELL" or r["sus"]:
        continue
    bs = [b for b in buy_by_tok.get(r["tok"], []) if b["ts"] < r["ts"]]
    if not bs:
        continue
    closes.append({**r, "buy": bs[-1]})

closes.sort(key=lambda c: c["ts"])
half = len(closes) // 2
TRAIN, OOS = closes[:half], closes[half:]
split_iso = datetime.fromtimestamp(closes[half - 1]["ts"], WIB).strftime("%d/%m %H:%M")

def perf(grp):
    if not grp:
        return "n=0"
    w = [c for c in grp if c["usd_eff"] > 0]
    g = sum(c["usd_eff"] for c in w)
    l = -sum(c["usd_eff"] for c in grp if c["usd_eff"] < 0)
    pf = (g / l) if l > 0 else float("inf")
    return f"n={len(grp)} WR={100*len(w)/len(grp):.0f}% PF={pf:.2f} S={g-l:+.0f}"

def gate_eval(name, fn):
    out = [f"GATE {name}"]
    for lab, grp in [("TRAIN", TRAIN), ("OOS", OOS)]:
        blocked = [c for c in grp if fn(c)]
        kept = [c for c in grp if not fn(c)]
        out.append(f"  {lab}: blokir {perf(blocked)} | lolos {perf(kept)}")
    print("\n".join(out))

print(f"kolom jurnal ada: exit_reason={'exit_reason' in hdr} reason={'reason' in hdr}")
print(f"total closes={len(closes)}  split TRAIN/OOS pada {split_iso} (TRAIN={len(TRAIN)} OOS={len(OOS)})")

# ---- distribusi liq_ratio_exit winners vs losers ----
for lab, grp in [("TRAIN", TRAIN), ("OOS", OOS)]:
    win = [c["liq_exit"] for c in grp if c["usd_eff"] > 0 and c["liq_exit"] is not None]
    los = [c["liq_exit"] for c in grp if c["usd_eff"] < 0 and c["liq_exit"] is not None]
    win.sort(); los.sort()
    med = lambda a: a[len(a)//2] if a else None
    print(f"liq_exit median  {lab}: WINNER={med(win)} (n={len(win)})  LOSER={med(los)} (n={len(los)})")

# ---- GATE ENTRY (kombi fitur entry; diuji kedua-dua belah) ----
MCAP_EDGE = 3_000_000.0
gate_eval("G1 mcap<3jt", lambda c: (c["buy"]["mcap"] or 0) < MCAP_EDGE)
gate_eval("G2 hd<=0", lambda c: (c["buy"]["hd"] is not None and c["buy"]["hd"] <= 0))
gate_eval("G3 vr<1.0", lambda c: (c["buy"]["vr"] is not None and c["buy"]["vr"] < 1.0))
gate_eval("G4 hd<=0 & mcap<3jt", lambda c: (c["buy"]["hd"] is not None and c["buy"]["hd"] <= 0 and (c["buy"]["mcap"] or 0) < MCAP_EDGE))
gate_eval("G5 vr<1 & mcap<3jt", lambda c: (c["buy"]["vr"] is not None and c["buy"]["vr"] < 1.0 and (c["buy"]["mcap"] or 0) < MCAP_EDGE))
gate_eval("G6 mcap>=50jt (b_mayor, live)", lambda c: (c["buy"]["mcap"] or 0) >= 50_000_000.0)
gate_eval("G7 hd<=0 | vr<1 (lemah satuan)", lambda c: (c["buy"]["hd"] is not None and c["buy"]["hd"] <= 0) or (c["buy"]["vr"] is not None and c["buy"]["vr"] < 1.0))

# ---- EXIT-SIDE: konteks reason x liq bucket (deskriptif) ----
print("\nEXIT reason x liq_exit<0.8 (liq kering saat keluar):")
for lab, grp in [("TRAIN", TRAIN), ("OOS", OOS)]:
    dry = [c for c in grp if c["liq_exit"] is not None and c["liq_exit"] < 0.8]
    print(f"  {lab}: liq-kering {perf(dry)}")
    for c in sorted(dry, key=lambda x: x["usd_eff"])[:5]:
        iso = datetime.fromtimestamp(c["ts"], WIB).strftime("%d/%m %H:%M")
        print(f"    {iso} {c['tok']} out={c['usd_eff']:+.0f} liq={c['liq_exit']} reason={c['reason']!r}")

# ---- LQ overlay (rule LQ shadow live): counterfactual vs actual close ----
hits = []
with open(SH, encoding="utf-8", errors="ignore") as fh:
    for ln in fh:
        try:
            r = json.loads(ln)
        except Exception:
            continue
        if r.get("rule") == "LQ":
            hits.append(r)
print(f"\nLQ overlay live hits: n={len(hits)}")
for h in hits:
    tok = (h.get("token16") or "").lower()
    hts = h.get("ts", 0)
    cands = [c for c in closes if c["tok"] == tok and c["buy"]["ts"] < hts < c["ts"] + 6 * 3600]
    c = min(cands, key=lambda x: abs(x["ts"] - hts)) if cands else None
    wp = None
    try:
        wp = (float(h["live_px"]) / float(h["entry_px"]) - 1) * 100.0
    except Exception:
        pass
    if c:
        print(f"  {h.get('iso','?')} {tok} would={wp:+.1f}% vs actual close={c['usd_eff']:+.0f} (ts diff {abs(c['ts']-hts)/3600:.1f}j)")
    else:
        print(f"  {h.get('iso','?')} {tok} would={wp if wp is None else round(wp,1)}% vs close: TAK KEPASANG")

# ---- ERA LIVE side-note ----
live = [c for c in closes if c["age_d"] < 6]
print(f"\nERA LIVE closes={len(live)} {perf(live)}")
print("DONE")
