# K240b — Counterfactual trail C via shadow_exit overlay (RH). READ-ONLY, 0 API.
#
# Prereg (sebelum komputasi):
#   Policy P(t') = TP & NOMFE & SL TIDAK berubah; hanya trail 10% -> t% (t' in 6/8/12).
#   Untuk tiap trade C (entry >= 28/11):
#     - cf(t') = would_pct row TERAWAL (token, TRt', entry) dgn ts <= close_ts,
#       dipotong biaya exit ~1% (proxy exit_cost_pct baris tsb bila ada).
#     - tanpa row / row ts > close_ts = trade TIDAK berubah (cf = actual).
#   Data censored (row hilang pd exit TRAIL_LIVE) dihitung & dilapor — kalau >30%
#   dari TRAIL_LIVE, tes dinyatakan lemah.
#   VONIS (per split TRAIN 28/11-02/12 & OOS >=03/12):
#     PASS jika Σcf > Σactual + $10 di OOS DAN arah sama di TRAIN,
#     dan tidak ada trade yg cf-nya lebih buruk > $5 (anti look-ahead artifact).
#   Catatan jujur: n C kecil (37) -> vonis apapun = indikatif, bukan kontrak.
import csv, json, datetime
from collections import defaultdict

WIB = datetime.timezone(datetime.timedelta(hours=7))
START = datetime.datetime(2026, 11, 28, tzinfo=WIB).timestamp()
TRAIN_END = datetime.datetime(2026, 12, 3, tzinfo=WIB).timestamp()  # OOS mulai 03/12 00:00

def fnum(s, d=0.0):
    try:
        return float(s)
    except (TypeError, ValueError):
        return d

J = r"D:\bots\trenches-playbook-bot\logs\regime_journal.csv"
S = r"D:\bots\trenches-playbook-bot\logs\regime_shadow_exit.jsonl"

buys = {}
trades = []
with open(J, encoding="utf-8") as f:
    for r in csv.reader(f):
        if len(r) <= 6 or r[4] not in ("BUY", "SELL"):
            continue
        ts, tok, sym, lane = float(r[0]), r[1], r[2], r[3]
        if lane != "C_POSTPUMP" or ts < START:
            continue
        if r[4] == "BUY":
            buys.setdefault(tok, r)
        else:
            b = buys.get(tok)
            trades.append({
                "ts": ts, "tok": tok, "sym": sym,
                "out": fnum(r[7]), "usd": fnum(r[6]), "exit": r[32] if len(r) > 32 else "",
                "entry_ts": float(b[0]) if b else None,
                "entry_px": fnum(b[5]) if b else None,
                "entry_usd": fnum(b[33]) if b and len(b) > 33 and fnum(b[33]) else (fnum(b[6]) if b else 0.0),
                "exit_cost": fnum(r[16]) if len(r) > 16 else 0.0,
            })

# shadow rows TERAWAL per (token, rule, entry_px rounded)
first = {}
with open(S, encoding="utf-8") as f:
    for line in f:
        line = line.strip()
        if not line:
            continue
        try:
            d = json.loads(line)
        except Exception:
            continue
        if d.get("rule") not in ("TR6", "TR8", "TR12"):
            continue
        k = (str(d.get("token16")), d.get("rule"), round(fnum(d.get("entry_px")), 10))
        if k not in first or d["ts"] < first[k]["ts"]:
            first[k] = d

def cf_pct(t, trail_rule):
    """cf outcome pct utk policy trail=trail_rule, atau None=censored/tak relevan."""
    if t["entry_px"] is None or t["entry_px"] <= 0:
        return None
    best = None
    for entry_key in {round(t["entry_px"], 10), round(t["entry_px"], 8), round(t["entry_px"], 6)}:
        d = first.get((t["tok"][:16].lower(), trail_rule, entry_key))
        if d and (best is None or d["ts"] < best["ts"]):
            best = d
    if best is None:
        return None  # tak pernah terpicu sebelum close (atau data hilang)
    cost = t["exit_cost"] if t["exit_cost"] > 0 else 1.0
    return fnum(best.get("would_pct")) - cost

tot = defaultdict(float)
censored = defaultdict(int)
trail_live_total = 0
detail = []
for t in trades:
    is_trail_live = t["exit"] == "TRAIL_LIVE"
    if is_trail_live:
        trail_live_total += 1
    row = {"sym": t["sym"], "ts": t["ts"], "exit": t["exit"], "actual": t["usd"], "entry_usd": t["entry_usd"]}
    for tr in ("TR6", "TR8", "TR12"):
        p = cf_pct(t, tr)
        if p is None:
            if is_trail_live:
                censored[tr] += 1
            row[tr] = t["usd"]  # unchanged
        else:
            row[tr] = t["entry_usd"] * p / 100.0
    detail.append(row)

print(f"C trades sejak 28/11: n={len(trades)}  (TRAIL_LIVE: {trail_live_total})")
print(f"Censored TRAIL_LIVE tanpa row: TR6={censored['TR6']} TR8={censored['TR8']} TR12={censored['TR12']} dari {trail_live_total}")
print()
for tr in ("TR6", "TR8", "TR12"):
    for label, lo, hi in (("TRAIN", START, TRAIN_END), ("OOS  ", TRAIN_END, 1e18)):
        act = sum(r["actual"] for r in detail if lo <= r["ts"] < hi)
        cf = sum(r[tr] for r in detail if lo <= r["ts"] < hi)
        worse = [r for r in detail if lo <= r["ts"] < hi and r[tr] < r["actual"] - 5.0]
        print(f"{tr} {label}: actual={act:+8.2f}  cf={cf:+8.2f}  delta={cf-act:+7.2f}  trade-lebih-buruk>$5={len(worse)}")
    print()

# delta per trade TR8 (kandidat utama) utk transparansi
print("Detail delta TR8 per trade (hanya yg berubah):")
for r in sorted(detail, key=lambda x: x["ts"]):
    if abs(r["TR8"] - r["actual"]) > 0.5:
        w = datetime.datetime.fromtimestamp(r["ts"], WIB).strftime("%d/%m %H:%M")
        print(f"  {w} {r['sym']:<9} {r['exit']:<11} actual={r['actual']:+7.2f} cf={r['TR8']:+7.2f} d={r['TR8']-r['actual']:+7.2f}")
