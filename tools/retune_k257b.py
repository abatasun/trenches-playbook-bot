# -*- coding: utf-8 -*-
"""K257b — re-tune threshold via split-waktu, semua pakai NET PnL.

Protokol: docs/preregister_k257_retune_3012.md (kunci sebelum OOS).
IS  = pool lahir Okt-Nov 2026 (train)
OOS = pool lahir Des 2026 (vonis, dijalankan sekali di akhir)
"""
from __future__ import annotations

import csv
import glob
import json
import os
import statistics
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from trenches.config import TrenchesConfig
from trenches.candlefeed import load_ohlcv_csv
from trenches.backtest import replay

POOLS = sorted(glob.glob(str(Path(__file__).resolve().parent.parent / "data" / "pools" / "*.csv")))

# ambil data sekali, jangan baca CSV berulang
_cache = {}


def snaps_of(p: str):
    if p not in _cache:
        _cache[p] = load_ohlcv_csv(p)
    return _cache[p]


def first_month(p: str) -> str:
    s = snaps_of(p)
    if not s:
        return "?"
    return datetime.fromtimestamp(s[0].ts, tz=timezone.utc).strftime("%Y-%m")


IS = [p for p in POOLS if first_month(p) in ("2026-10", "2026-11")]
OOS = [p for p in POOLS if first_month(p) == "2026-12"]


def evaluate(cfg: TrenchesConfig, pools, label: str = "") -> dict:
    kron = sorted(pools, key=lambda p: snaps_of(p)[0].ts if snaps_of(p) else 0)
    curve = []
    worst = 0.0
    total = 0.0
    wins = losses = trades = 0
    winp, lossp = [], []
    for p in kron:
        sn = snaps_of(p)
        if not sn:
            continue
        res = replay(Path(p).stem[:14], sn, cfg)
        pnl = res.paper["net_realized_pnl_usd"]
        buys = sum(1 for e in res.events if e.kind.name == "BUY_TRANCHE")
        curve.append(pnl)
        total += pnl
        worst = min(worst, pnl)
        if buys > 0:
            trades += 1
            if pnl > 0:
                wins += 1
                winp.append(pnl)
            elif pnl < 0:
                losses += 1
                lossp.append(pnl)
    # MaxDD proxy pada kurva kumulatif
    cum = peak = 0.0
    maxdd = 0.0
    for x in curve:
        cum += x
        peak = max(peak, cum)
        maxdd = min(maxdd, cum - peak)
    wr = wins / trades if trades else 0.0
    avg_w = statistics.mean(winp) if winp else 0.0
    avg_l = statistics.mean(lossp) if lossp else 0.0
    exp = (wr * avg_w) - ((1 - wr) * abs(avg_l)) if trades else 0.0
    return {"label": label, "pools": len(kron), "total_net": round(total, 2),
            "trades": trades, "wins": wins, "losses": losses, "wr": round(wr, 3),
            "expectancy": round(exp, 2), "worst_pool": round(worst, 2),
            "maxdd": round(maxdd, 2)}


def sweep_1d(field: str, values, base: TrenchesConfig, base_res: dict):
    rows = []
    for v in values:
        cfg = TrenchesConfig.from_settings(**{field: v})
        r = evaluate(cfg, IS)
        rows.append((v, r))
    return rows


def main() -> int:
    base = TrenchesConfig()
    out = {"mode": "net_pnl_split_time", "n_is": len(IS), "n_oos": len(OOS)}

    base_is = evaluate(base, IS, "baseline-IS")
    print(f"IS pools={len(IS)} | OOS pools={len(OOS)}")
    print(f"BASELINE IS : {base_is}")

    sweeps = [
        ("absorb_bars", [6, 8, 10, 12]),
        ("reclaim_confirm_bars", [2, 3, 4]),
        ("reclaim_volume_mult", [1.5, 2.0, 2.5]),
        ("pump_pct", [75, 100, 150]),
        ("retrace_pct", [25, 30, 40]),
        ("volume_contract_mult", [0.5, 0.6, 0.75]),
        ("pump_volume_mult", [1.5, 2.0, 3.0]),
        ("min_checklist_score", [2, 3]),
    ]
    best_per_field = {}
    for field, values in sweeps:
        rows = sweep_1d(field, values, base, base_is)
        rows_sorted = sorted(rows, key=lambda t: t[1]["total_net"], reverse=True)
        best_v, best_r = rows_sorted[0]
        default_v = getattr(base, field)
        best_per_field[field] = {"value": best_v, "is_net": best_r["total_net"]}
        line = " | ".join(f"{v}:{r['total_net']:,.0f}" for v, r in rows)
        print(f"[{field}] default={default_v} -> {line}")
        print(f"    best={best_v} (net {best_r['total_net']:,.0f}, trades {best_r['trades']})")

    out["baseline_is"] = base_is
    out["best_per_field"] = best_per_field

    # kombinasi: maks 2 param berbeda dari default, pilih 2 field dgn gain terbesar
    gains = sorted(best_per_field.items(),
                   key=lambda kv: kv[1]["is_net"] - base_is["total_net"], reverse=True)
    cands = []
    for f1, info1 in gains[:2]:
        v1 = info1["value"]
        if v1 != getattr(base, f1):
            cands.append(TrenchesConfig.from_settings(**{f1: v1}))
            print(f"KANDIDAT 1-param: {f1}={v1} (IS net {info1['is_net']:,.0f})")
    if len(cands) >= 2:
        f1, i1 = gains[0]
        f2, i2 = gains[1]
        if i1["value"] != getattr(base, f1) and i2["value"] != getattr(base, f2):
            combo = TrenchesConfig.from_settings(**{f1: i1["value"], f2: i2["value"]})
            r = evaluate(combo, IS, f"combo-{f1}-{f2}")
            cands.append(combo)
            print(f"KANDIDAT combo : {f1}={i1['value']} + {f2}={i2['value']} IS {r}")

    out["candidates"] = [c.__dict__ if hasattr(c, "__dict__") else str(c) for c in cands]

    json_path = Path(__file__).resolve().parent.parent / "logs" / "k257b_retune_is.json"
    json_path.write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\nIS selesai -> {json_path}")
    print("OOS TIDAK dijalankan di tahap ini (protokol prereg).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
