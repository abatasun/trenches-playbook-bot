# -*- coding: utf-8 -*-
"""[K190 27/11] A/B replay: syarat histori minimum sebelum ENTRY_1.

Hipotesis: entry di pool berhistori tipis (<60 bar) lebih sering gagal, karena
pump/retrace/reclaim belum matang. Arm:
  baseline : min_bars=0   (perilaku live sekarang)
  B        : min_bars=60
  C        : min_bars=150
Path bar identik; hanya entry di bar ke-i < min_bars yang diblokir.

Read-only: tidak menyentuh lane live, tidak menulis state.
Contoh: python tools/minbar_ab_replay.py --split 2026-11-15
"""
import argparse
import csv
import glob
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))

from trenches.config import TrenchesConfig          # noqa: E402
from trenches.machine import (                      # noqa: E402
    EventKind,
    MarketSnapshot,
    PostPumpReclaimMachine,
)

SELL = (EventKind.SELL_TP, EventKind.SELL_SL, EventKind.SELL_TIME, EventKind.SELL_FULL)


def load(path):
    bars = []
    with open(path, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            try:
                bars.append((float(r["ts"]), float(r["open"]), float(r["high"]),
                             float(r["low"]), float(r["close"]), float(r["volume_usd"])))
            except (KeyError, TypeError, ValueError):
                continue
    bars.sort(key=lambda b: b[0])
    return bars


def run_pool(bars, min_bars, capital=1000.0, liq=50_000.0):
    """Satu pool, satu arm. Kembalikan dict hasil (realized + MTM)."""
    cfg = TrenchesConfig()
    m = PostPumpReclaimMachine("pool", cfg)
    cash, units, cost = capital, 0.0, 0.0
    entries, fees = 0, 0.0
    created = bars[0][0] if bars else 0.0
    # Arm gate: mulai MENGAMATI setelah min_bars ada. Memblokir event beli saja
    # tidak sah — state machine sudah terlanjur transisi, setup "terpakai"
    # tanpa posisi, lalu tidak pernah re-arm.
    feed = bars[min_bars:] if min_bars else bars
    last = None
    for i, (ts, o, h, l, c, v) in enumerate(feed):
        last = c
        snap = MarketSnapshot(ts=ts, price_usd=c, volume_usd=v,
                              liquidity_usd=liq, pool_created_ts=created)
        for ev in m.step(snap):
            if ev.kind is EventKind.BUY_TRANCHE:
                usd = capital * cfg.alloc_frac[min(max(ev.tranche - 1, 0), 2)]
                if cash < usd or c <= 0:
                    continue
                cash -= usd
                cost += usd
                units += usd / c
                entries += 1
            elif ev.kind in SELL and units > 0:
                frac = ev.close_frac if ev.close_frac and ev.close_frac > 0 else 1.0
                u = units * min(frac, 1.0)
                if u <= 0 or c <= 0:
                    continue
                cash += u * c
                units -= u
                fees += u * c * 0.01  # biaya kasar 1% (konservatif)
    mtm = cash + units * (last or 0.0) - fees
    return {
        "entries": entries,
        "realized": round(cash + units * (last or 0.0) - fees - capital, 2),
        "open_units": round(units, 6),
        "bars": len(bars),
    }


def summarize(rows):
    """Agregat pool-level: WR/PF dari pnl per pool (bukan per tranche)."""
    n = len(rows)
    if n == 0:
        return {"pools": 0, "entries": 0, "pnl": 0.0, "wr": 0.0, "pf": 0.0}
    pnl = [r["realized"] for r in rows]
    wins = [x for x in pnl if x > 0]
    losses = [x for x in pnl if x < 0]
    gw = sum(wins)
    gl = abs(sum(losses))
    return {
        "pools": n,
        "entries": sum(r["entries"] for r in rows),
        "pnl": round(sum(pnl), 2),
        "wr": round(100.0 * len(wins) / n, 1),
        "pf": round(gw / gl, 2) if gl else (999.0 if gw else 0.0),
    }


def main():
    ap = argparse.ArgumentParser(description="A/B min-bars entry (read-only)")
    ap.add_argument("--dir", default=os.path.join(ROOT, "data", "pools"))
    ap.add_argument("--arms", default="0,60,150")
    ap.add_argument("--split", default=None, help="YYYY-MM-DD (batas TRAIN/TEST)")
    ap.add_argument("--min-bars-data", type=int, default=30)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()

    from datetime import datetime, timezone
    arms = [int(x) for x in a.arms.split(",") if x.strip()]
    files = sorted(glob.glob(os.path.join(a.dir, "*.csv")))
    split_ts = None
    if a.split:
        split_ts = datetime.strptime(a.split, "%Y-%m-%d").replace(tzinfo=timezone.utc).timestamp()

    segs = ("TRAIN", "TEST") if split_ts else ("ALL",)
    out = {}
    for arm in arms:
        for seg in segs:
            rows = []
            for fp in files:
                bars = load(fp)
                if split_ts:
                    bars = [b for b in bars if (b[0] < split_ts) == (seg == "TRAIN")]
                if len(bars) < a.min_bars_data:
                    continue
                r = run_pool(bars, arm)
                if r["entries"] > 0:
                    rows.append(r)
            out[f"{arm}/{seg}"] = summarize(rows)
    print("arm/seg      pools entries      pnl      WR      PF")
    for k, v in out.items():
        print("%-11s %5d %7d %+9.2f %6.1f%% %6.2f"
              % (k, v["pools"], v["entries"], v["pnl"], v["wr"], v["pf"]))
    if a.json:
        print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
