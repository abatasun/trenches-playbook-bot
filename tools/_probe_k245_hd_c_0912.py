# -*- coding: utf-8 -*-
# K245 provisional: join shadow_vr_entry (BUY C forward dgn holders_delta) -> close jurnal
# + audit staleness hd=0.0 (pola K240d) + bacaan hd<=0 vs hd>0 (BUKAN vonis, n kecil)
import csv, json, os, sys
from datetime import datetime, timezone, timedelta
sys.path.insert(0, "D:/bots/trenches-playbook-bot/tools")
import journal_sidecar as js

REPO = "D:/bots/trenches-playbook-bot"
J = os.path.join(REPO, "logs", "regime_journal.csv")
SH = os.path.join(REPO, "logs", "regime_shadow_vr_entry.jsonl")
WIB = timezone(timedelta(hours=7))
NOW = datetime(2026, 12, 9, 6, 30, tzinfo=WIB)
corr = js.load_corrections()

def f(x):
    try:
        v = float(x)
        return v if v == v else None
    except Exception:
        return None

# journal closes (semua regime; filter C via token di shadow)
sell_by_tok, buys = {}, []
with open(J, encoding="utf-8", newline="") as fh:
    for r in csv.DictReader(fh):
        try:
            ts = int(float(r["ts"]))
        except Exception:
            continue
        tok = r["token"][:16].lower()
        if r["event_kind"] == "SELL":
            try:
                usd_w = float(r["usd"] or 0.0)
            except Exception:
                continue
            sus = abs(usd_w) >= 400 or "intra-bar" in (r.get("msg") or "")
            if sus:
                continue
            sell_by_tok.setdefault(tok, []).append(
                {"ts": ts, "usd_eff": js.usd_real(corr, ts, r["token"], usd_w)})
        elif r["event_kind"] == "BUY":
            buys.append({"tok": tok, "ts": ts, "hd": f(r["holders_delta"]),
                         "reg": r["regime"]})

rows = []
with open(SH, encoding="utf-8", errors="ignore") as fh:
    for ln in fh:
        try:
            rows.append(json.loads(ln))
        except Exception:
            continue

joined, no_close = [], 0
for r in rows:
    tok = (r.get("token16") or "").lower()
    bts = r.get("ts", 0)
    sells = [s for s in sell_by_tok.get(tok, []) if s["ts"] > bts]
    if not sells:
        no_close += 1
        continue
    s = min(sells, key=lambda x: x["ts"])
    joined.append({**r, "close_ts": s["ts"], "usd_eff": s["usd_eff"],
                   "hold_h": (s["ts"] - bts) / 3600.0})

joined.sort(key=lambda x: x["ts"])
half = len(joined) // 2

def perf(grp):
    if not grp:
        return "n=0"
    w = [c for c in grp if c["usd_eff"] > 0]
    g = sum(c["usd_eff"] for c in w)
    l = -sum(c["usd_eff"] for c in grp if c["usd_eff"] < 0)
    pf = (g / l) if l > 0 else float("inf")
    return f"n={len(grp)} WR={100*len(w)/len(grp):.0f}% PF={pf:.2f} S={g-l:+.0f}"

print(f"shadow rows={len(rows)} | joined-close={len(joined)} | belum close={no_close}")

# audit hd
hd0 = [r for r in rows if r.get("holders_delta") == 0.0]
hd_pos = [r for r in rows if (r.get("holders_delta") or 0) > 0]
hd_neg = [r for r in rows if (r.get("holders_delta") or 0) < 0]
print(f"hd distribusi: <=0: {len(hd0)+len(hd_neg)} (persis 0.0: {len(hd0)}) | >0: {len(hd_pos)}")

# crosscheck hd=0.0 vs jurnal BUY di window +-2j (stale atau beneran nol?)
print("\nAUDIT hd=0.0 (shadow vs jurnal BUY +-2j):")
for r in hd0[:8]:
    tok = (r.get("token16") or "").lower()
    cand = [b for b in buys if b["tok"] == tok and abs(b["ts"] - r["ts"]) < 2 * 3600]
    jhd = cand[-1]["hd"] if cand else None
    print(f"  {r['iso']} {r.get('symbol','')} shadow_hd={r.get('holders_delta')} journal_hd={jhd}")

# bacaan gate (BUKAN vonis)
print("\nGATE hd<=0 (shadow C, joined; split-waktu 50/50):")
for lab, grp in [("AWAL", joined[:half]), ("AKHIR", joined[half:])]:
    blocked = [c for c in grp if (c.get("holders_delta") or 0) <= 0]
    kept = [c for c in grp if (c.get("holders_delta") or 0) > 0]
    print(f"  {lab}: blokir {perf(blocked)} | lolos {perf(kept)}")

print("\nDetail close (semua):")
for c in joined:
    hd = c.get("holders_delta")
    print(f"  {c['iso']} {c.get('symbol','')[:9]:9s} hd={hd} out={c['usd_eff']:+.0f} hold={c['hold_h']:.0f}j")
print("DONE")
