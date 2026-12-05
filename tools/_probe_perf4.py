# -*- coding: utf-8 -*-
# Probe 4: rekonsiliasi open dari jurnal, equity log live, kinerja macro-accum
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
with open(os.path.join(LOGS, "regime_journal.csv"), encoding="utf-8") as fh:
    rows = list(csv.DictReader(fh))

# ---- open positions dari jurnal: BUY usd - SELL usd per token ----
flow = defaultdict(lambda: {"buy": 0.0, "sell": 0.0, "n_buy": 0, "n_sell": 0, "last_ts": 0, "sym": "", "reg": ""})
for r in rows:
    tok = r["token"]; k = r["event_kind"]
    d = flow[tok]
    d["last_ts"] = max(d["last_ts"], f(r["ts"], 0))
    d["sym"] = r["symbol"] or tok[:8]
    if k == "BUY":
        d["buy"] += f(r["usd"], 0); d["n_buy"] += 1; d["reg"] = r["regime"]
    elif k == "SELL":
        d["sell"] += f(r["usd"], 0); d["n_sell"] += 1

opens = [(tok, d) for tok, d in flow.items() if d["buy"] - d["sell"] > 0.5]
p("== OPEN (rekonsiliasi jurnal BUY-SELL) ==")
p("n token dgn sisa modal:", len(opens))
tot_open_cost = 0.0
for tok, d in sorted(opens, key=lambda kv: -(kv[1]["buy"]-kv[1]["sell"])):
    rem = d["buy"] - d["sell"]
    tot_open_cost += rem
    p(f"  {d['sym'][:12]:12} {d['reg'][:11]:11} sisa=${rem:8.2f} (buy ${d['buy']:.0f} / sell ${d['sell']:.0f}) last={ts2str(d['last_ts'])}")
p(f"TOTAL modal tersisa di posisi open: ${tot_open_cost:.2f}")

# realized pnl per bulan dari usd
p("")
p("== REALIZED pnl per bulan (Σ usd SELL) ==")
bymo = defaultdict(lambda: {"pnl": 0.0, "n": 0})
for r in rows:
    if r["event_kind"] == "SELL":
        mo = time.strftime("%Y-%m", time.localtime(f(r["ts"])))
        bymo[mo]["pnl"] += f(r["usd"], 0); bymo[mo]["n"] += 1
for mo in sorted(bymo):
    p(f"  {mo}: n={bymo[mo]['n']:3d} Σpnl=${bymo[mo]['pnl']:+.2f}")

# ---- regime_live.log: equity ----
p("")
p("== regime_live.log (tail 45) ==")
with open(os.path.join(LOGS, "regime_live.log"), encoding="utf-8", errors="replace") as fh:
    tail = fh.read().splitlines()[-45:]
for l in tail:
    p("  ", l[:170])

# equity history: grep 'equity' pattern occurrences per hari terakhir (dari log besar, ambil max ts)
eq = []
with open(os.path.join(LOGS, "regime_live.log"), encoding="utf-8", errors="replace") as fh:
    for l in fh:
        m = re.search(r"\[(\d{2}:\d{2}:\d{2})\].*equity=\$([\d,\.]+)", l)
        if m:
            eq.append((m.group(1), m.group(2).replace(",", "")))
if eq:
    p("")
    p(f"  baris equity terbaca: {len(eq)} | equity terakhir: ${eq[-1][1]} @ {eq[-1][0]}")

# ---- MACRO ACCUM BOT ----
p("")
p("== MACRO-ACCUM-BOT (signal-only, alert TG) ==")
M = "D:/bots/macro-accum-bot"
sh = os.path.join(M, "logs", "scan_history.jsonl")
if os.path.exists(sh):
    with open(sh, encoding="utf-8") as fh:
        scans = [json.loads(l) for l in fh if l.strip()]
    p("  scan_history baris:", len(scans), "| rentang:", ts2str(scans[0].get("ts", scans[0].get("ts_iso", 0))), "→", ts2str(scans[-1].get("ts", 0)))
    sig = [s for s in scans if s.get("signal") or s.get("action") or s.get("rules_fired")]
    p("  dgn signal/action:", len(sig))
    for s in scans[-3:]:
        p("   last:", json.dumps(s)[:260])
for jf in ["backtest_result.json", "signal_sweep_2026.json", "rule_replay.json"]:
    fpj = os.path.join(M, "logs", jf)
    if os.path.exists(fpj):
        try:
            j = json.load(open(fpj, encoding="utf-8"))
            p(f"  -- {jf}: {json.dumps(j)[:700]}")
        except Exception as e:
            p(f"  -- {jf}: err {e}")
st = os.path.join(M, "data", "state.json")
if os.path.exists(st):
    j = json.load(open(st, encoding="utf-8"))
    p("  state keys:", list(j.keys()))
    p("  last_scan_ts:", ts2str(j.get("last_scan_ts", 0)), "| regime:", j.get("regime", {}).get("name"))
    # rule states / positions
    for k in j:
        if k not in ("score_history", "regime"):
            p(f"  {k}:", json.dumps(j[k])[:220])

open("D:/bots/_konsol_perf4.txt", "w", encoding="utf-8").write("\n".join(OUT))
print("written", len(OUT))
