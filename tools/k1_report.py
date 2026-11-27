# -*- coding: utf-8 -*-
"""[K189c 27/11] Rekap read-only K1 paper: WR, PF, expectancy, hold, per pool.

Pakai: python tools/k1_report.py [--journal logs/live_journal.csv]
Tidak menulis file apa pun — aman dijalankan kapan saja.
"""
import argparse
import csv
import json
import os
from collections import OrderedDict

BUY = ("BUY",)
EXIT = ("SELL", "EXIT", "CLOSE", "TP", "SL")


def _kind(k):
    k = (k or "").upper()
    if any(k.startswith(x) for x in BUY):
        return "buy"
    if any(x in k for x in EXIT):
        return "exit"
    return None


def load(path):
    pos = OrderedDict()
    with open(path, newline="", encoding="utf-8", errors="replace") as f:
        for r in csv.DictReader(f):
            side = _kind(r.get("kind"))
            if not side:
                continue
            tok = (r.get("token") or "").strip()
            if not tok:
                continue
            p = pos.setdefault(tok, {"buy_usd": 0.0, "buy_units": 0.0,
                                     "sell_usd": 0.0, "sell_units": 0.0,
                                     "t0": None, "t1": None, "kinds": []})
            ts = float(r.get("ts") or 0)
            usd = float(r.get("usd") or 0)
            units = float(r.get("units") or 0)
            if side == "buy":
                p["buy_usd"] += usd
                p["buy_units"] += units
                p["t0"] = ts if p["t0"] is None else min(p["t0"], ts)
            else:
                p["sell_usd"] += usd
                p["sell_units"] += units
                p["t1"] = ts if p["t1"] is None else max(p["t1"], ts)
            p["kinds"].append(r.get("kind"))
    return pos


def summarize(pos):
    closed, open_ = [], []
    for tok, p in pos.items():
        if p["sell_units"] <= 0:
            open_.append((tok, p))
            continue
        share = min(1.0, p["sell_units"] / p["buy_units"]) if p["buy_units"] else 1.0
        cost = p["buy_usd"] * share
        pnl = p["sell_usd"] - cost
        hold_h = ((p["t1"] - p["t0"]) / 3600.0) if (p["t0"] and p["t1"]) else 0.0
        closed.append({"token": tok, "pnl": pnl, "cost": cost, "hold_h": hold_h,
                       "roi": (pnl / cost * 100.0) if cost else 0.0})
    return closed, open_


def _live_state(state_dir, tok):
    """True kalau pool masih punya state aktif (posisi nyata, bukan sisa jurnal)."""
    p = os.path.join(state_dir, tok + ".json")
    if not os.path.exists(p):
        return False
    try:
        with open(p, encoding="utf-8") as f:
            d = json.load(f)
        return bool(d.get("entries"))
    except Exception:
        return False


def main():
    ap = argparse.ArgumentParser(description="Rekap K1 paper (read-only)")
    ap.add_argument("--state-dir", default="logs/live_state")
    ap.add_argument("--journal", default="logs/live_journal.csv")
    ap.add_argument("--min-trades", type=int, default=20)
    a = ap.parse_args()
    pos = load(a.journal)
    closed, open_ = summarize(pos)
    print("jurnal   : %s" % a.journal)
    print("pool     : %d | closed: %d | open: %d" % (len(pos), len(closed), len(open_)))
    for c in sorted(closed, key=lambda x: -x["pnl"]):
        print("  %-14s pnl=$%+8.2f roi=%+7.1f%% hold=%5.1fj" % (
            c["token"][:12], c["pnl"], c["roi"], c["hold_h"]))
    wins = [c for c in closed if c["pnl"] > 0]
    loss = [c for c in closed if c["pnl"] <= 0]
    gw = sum(c["pnl"] for c in wins)
    gl = abs(sum(c["pnl"] for c in loss))
    n = len(closed)
    wr = (len(wins) / n * 100.0) if n else 0.0
    pf = (gw / gl) if gl else (float("inf") if gw else 0.0)
    tot = gw - gl
    print("")
    print("WR       : %.1f%% (%d win / %d loss)" % (wr, len(wins), len(loss)))
    print("PF       : %.2f  (gross win $%.2f / gross loss $%.2f)" % (pf, gw, gl))
    print("PnL      : $%+.2f  (avg $%+.2f/trade)" % (tot, (tot / n) if n else 0.0))
    if open_:
        nyata = [(t, p) for t, p in open_ if _live_state(a.state_dir, t)]
        sisa = [(t, p) for t, p in open_ if not _live_state(a.state_dir, t)]
        print("open     : %d posisi aktif" % len(nyata))
        for tok, p in nyata:
            print("  %-14s modal=$%.2f units=%.4f" % (tok[:12], p["buy_usd"], p["buy_units"]))
        if sisa:
            print("  sisa jurnal (tanpa state, abaikan): %d pool" % len(sisa))
    cukup = n >= a.min_trades
    print("")
    print("sampel   : %d/%d -> %s" % (n, a.min_trades,
          "cukup untuk dinilai" if cukup else "BELUM cukup, jangan ambil kesimpulan"))
    return 0 if cukup else 0


if __name__ == "__main__":
    raise SystemExit(main())
