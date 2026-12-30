# K240c — Counterfactual trail C v2 (RH). READ-ONLY, 0 API.
# Fix dari K240b: pairing per SEGMENT posisi (BUY_i .. BUY_{i+1}), entry_px rel-tol 0.3%,
# window row_ts in [buy_ts, close_ts]. cf = would_pct - exit_cost (default 1%).
# Prereg vonis (sama dgn K240b): PASS per split jika Σcf > Σactual + $10 (OOS)
# DAN arah sama di TRAIN DAN tidak ada posisi yg lebih buruk > $5.
import csv, json, datetime
from collections import defaultdict

WIB = datetime.timezone(datetime.timedelta(hours=7))
START = datetime.datetime(2026, 11, 28, tzinfo=WIB).timestamp()
OOS = datetime.datetime(2026, 12, 3, tzinfo=WIB).timestamp()

def fnum(s, d=0.0):
    try: return float(s)
    except (TypeError, ValueError): return d

J = r"D:\bots\trenches-playbook-bot\logs\regime_journal.csv"
S = r"D:\bots\trenches-playbook-bot\logs\regime_shadow_exit.jsonl"

# --- 1) rebuild segmen posisi C ---
segs = []          # dict per posisi: token, sym, buy_ts, close_ts, entry_px, entry_usd, usd_actual, exit_last
open_tok = {}      # token -> index segmen aktif
with open(J, encoding="utf-8") as f:
    for r in csv.reader(f):
        if len(r) <= 6 or r[4] not in ("BUY", "SELL"): continue
        ts, tok, sym, lane = float(r[0]), r[1], r[2], r[3]
        if lane != "C_POSTPUMP" or ts < START: continue
        if r[4] == "BUY":
            eu = fnum(r[33]) if len(r) > 33 and fnum(r[33]) else fnum(r[6])
            i = open_tok.get(tok)
            if i is None or segs[i]["closed"]:
                segs.append({"tok": tok, "sym": sym, "buy_ts": ts, "close_ts": None,
                             "entry_px": fnum(r[5]), "entry_usd": eu, "usd": 0.0,
                             "exit": "", "closed": False})
                open_tok[tok] = len(segs) - 1
            else:  # tranche tambahan
                segs[i]["entry_usd"] += eu
        else:
            i = open_tok.get(tok)
            if i is None: continue
            seg = segs[i]
            seg["usd"] += fnum(r[6])
            seg["exit"] = r[32] if len(r) > 32 else seg["exit"]
            seg["close_ts"] = ts
            seg["closed"] = True   # re-entry diperbolehkan -> segmen ditutup di SELL
            # catatan: partial TP juga menutup segmen utk keperluan window (aproksimasi)

segs = [s for s in segs if s["close_ts"]]
print(f"segmen posisi C: {len(segs)}")

# --- 2) shadow rows, key (token, rule) -> list rows sorted by ts ---
bytok = defaultdict(list)
with open(S, encoding="utf-8") as f:
    for line in f:
        line = line.strip()
        if not line: continue
        try: d = json.loads(line)
        except Exception: continue
        if d.get("rule") not in ("TR6", "TR8", "TR12"): continue
        bytok[str(d.get("token16"))].append(d)
for lst in bytok.values():
    lst.sort(key=lambda x: x["ts"])

def cf_pct(seg, rule):
    """None = censor; else outcome pct counterfactual."""
    ep, bts, cts = seg["entry_px"], seg["buy_ts"], seg["close_ts"]
    if not ep or ep <= 0: return None
    best = None
    for d in bytok.get(seg["tok"][:16].lower(), []):
        if d["rule"] != rule: continue
        if not (bts - 60 <= d["ts"] <= cts + 60): continue
        rel = abs(d["entry_px"] / ep - 1.0)
        if rel > 0.003: continue
        best = d; break   # sorted -> first = earliest
    if best is None: return None
    ec = best.get("liq_ratio")
    return fnum(best.get("would_pct")) - 1.0  # biaya exit ~1%

# --- 3) agregat ---
res = defaultdict(lambda: defaultdict(float))
cens = defaultdict(int)
worse = defaultdict(list)
rows_out = []
for s in segs:
    split = "TRAIN" if s["buy_ts"] < OOS else "OOS"
    for rule in ("TR6", "TR8", "TR12"):
        p = cf_pct(s, rule)
        if p is None:
            cens[rule] += 1
            cf_usd = s["usd"]
        else:
            cf_usd = s["entry_usd"] * p / 100.0
        res[rule][split] += cf_usd
        res[rule][split + "_act"] += s["usd"]
        if cf_usd < s["usd"] - 5.0:
            worse[rule].append((s["sym"], s["usd"], cf_usd, split))
    rows_out.append(s)

act = {sp: sum(s["usd"] for s in segs if ("TRAIN" if s["buy_ts"] < OOS else "OOS") == sp) for sp in ("TRAIN", "OOS")}
print(f"Σ actual: TRAIN={act['TRAIN']:+.2f}  OOS={act['OOS']:+.2f}")
print(f"censored (tanpa row match): TR6={cens['TR6']} TR8={cens['TR8']} TR12={cens['TR12']} dari {len(segs)}")
print()
verdict = {}
for rule in ("TR6", "TR8", "TR12"):
    line = f"{rule}: "
    ok = True
    for sp in ("TRAIN", "OOS"):
        a, c = res[rule][sp + "_act"], res[rule][sp]
        line += f"{sp} act={a:+8.2f} cf={c:+8.2f} d={c-a:+7.2f} | "
    nw = len(worse[rule])
    line += f"lebih-buruk>$5={nw}"
    oos_pass = res[rule]["OOS"] > res[rule]["OOS_act"] + 10.0
    train_dir = res[rule]["TRAIN"] > res[rule]["TRAIN_act"]
    verdict[rule] = oos_pass and train_dir and nw == 0
    print(line)

print()
for rule in ("TR6", "TR8", "TR12"):
    print(f"VONIS {rule}: {'PASS' if verdict[rule] else 'GUGUR/LEMAH'}")
    for sym, a, c, sp in worse[rule]:
        print(f"   lebih buruk: {sp} {sym} act={a:+.2f} cf={c:+.2f}")
