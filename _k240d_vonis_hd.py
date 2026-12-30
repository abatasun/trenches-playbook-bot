# K240d-vonis — penerapan vonis prereg K240d + audit staleness holders_delta.
# READ-ONLY, 0 API. Vonis prereg (dari docstring _k240d):
#   OOS lolos jika: PnL terblokir <= -20  DAN  PnL terselamatkan (terblokir
#   positif) <= 50% dari |nilai blokir|.
# Audit stale (jejak K209): nilai holders_delta identik utk token sama pada
# hari berbeda = snapshot stale -> fitur tidak bisa dipercaya sbg gate.
import csv, datetime
from collections import defaultdict

WIB = datetime.timezone(datetime.timedelta(hours=7))
START = datetime.datetime(2026, 11, 28, tzinfo=WIB).timestamp()
OOS = datetime.datetime(2026, 12, 3, tzinfo=WIB).timestamp()

def fnum(s, d=None):
    try:
        return float(s)
    except (TypeError, ValueError):
        return d

buys = {}
rows_c = []
all_events = []
with open(r"D:\bots\trenches-playbook-bot\logs\regime_journal.csv", encoding="utf-8") as f:
    for r in csv.reader(f):
        if len(r) <= 33 or r[4] not in ("BUY", "SELL"):
            continue
        ts, tok = float(r[0]), r[1]
        if r[3] != "C_POSTPUMP" or ts < START:
            continue
        hd = fnum(r[9])
        all_events.append((ts, tok, r[2], r[4], hd))
        if r[4] == "BUY":
            buys.setdefault(tok, []).append({"ts": ts, "sym": r[2], "usd": fnum(r[6], 0.0), "hd": hd, "mcap": fnum(r[14])})
        else:
            b = buys.get(tok)
            if b:
                rows_c.append((b.pop(0), fnum(r[6], 0.0)))

# --- Vonis prereg per kandidat ---
def vonis(name, fn):
    out = [name]
    for label, lo, hi in (("TRAIN", START, OOS), ("OOS", OOS, 1e18)):
        kept = [u for b, u in rows_c if lo <= b["ts"] < hi and fn(b)]
        block = [(b, u) for b, u in rows_c if lo <= b["ts"] < hi and not fn(b)]
        bsum = sum(u for _, u in block)
        rescued = sum(u for _, u in block if u > 0)
        ok = (bsum <= -20) and (rescued <= 0.5 * abs(bsum) if bsum < 0 else False)
        out.append(f"{label}: blocked={bsum:+8.2f}(n={len(block)}) rescued_pos={rescued:+7.2f} kept={sum(kept):+8.2f}(n={len(kept)}) -> {'LOLOS' if ok else 'GUGUR'}")
    return "\n    ".join(out)

CANDS = [
    ("F2 hd>0",        lambda b: b["hd"] is not None and b["hd"] > 0),
    ("F2+ mcap>=100k", lambda b: b["hd"] is not None and b["hd"] > 0 and (b["mcap"] or 0) >= 100_000),
    ("F2t hd>=25",     lambda b: b["hd"] is not None and b["hd"] >= 25),
]
print("VONIS PREREG (hanya OOS yang menentukan):")
for name, fn in CANDS:
    print(f"  {name}\n    {vonis(name, fn)}")

# --- Audit staleness holders_delta (per token, antar event) ---
print("\nAUDIT STALENESS holders_delta (C events, token dgn >=2 event):")
by_tok = defaultdict(list)
for ts, tok, sym, kind, hd in all_events:
    by_tok[(tok, sym)].append((ts, kind, hd))
n_stale_tok = 0
for (tok, sym), evs in sorted(by_tok.items()):
    evs.sort()
    if len(evs) < 2:
        continue
    pairs = [(datetime.datetime.fromtimestamp(a[0], WIB).strftime("%d/%H%M"), a[1], a[2], b[2]) for a, b in zip(evs, evs[1:])]
    same = [p for p in pairs if p[2] is not None and p[3] is not None and p[2] == p[3]]
    if same:
        n_stale_tok += 1
        print(f"  {sym} {tok[:8]}: {len(same)} pasang Δ identik: {same[:3]}")
print(f"  total token dgn tanda stale: {n_stale_tok}")

# coverage hd per split
for label, lo, hi in (("TRAIN", START, OOS), ("OOS", OOS, 1e18)):
    sel = [(b, u) for b, u in rows_c if lo <= b["ts"] < hi]
    cov = sum(1 for b, _ in sel if b["hd"] is not None)
    print(f"coverage hd {label}: {cov}/{len(sel)}")

# open C positions sekarang (BUY tanpa SELL FIFO)
open_pos = {t: v for t, v in buys.items() if v}
print(f"\nC BUY belum ke-pair (open/anti-klimaks): {len(open_pos)}")
for t, v in list(open_pos.items())[:6]:
    for b in v:
        print(f"  {b['sym']} {t[:8]} ts={datetime.datetime.fromtimestamp(b['ts'], WIB).strftime('%d/%H:%M')} hd={b['hd']}")
