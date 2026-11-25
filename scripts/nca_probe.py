#!/usr/bin/env python3
"""
nca_probe.py — Probe read-only Gate No-Chase-ATH (PRE-REGISTERED 17/11/2026).

Menghitung G1/G2/G3 untuk tiap event jurnal engine 4663 dan mencatat what-if ke
logs/nca_probe.jsonl. TIDAK mengubah perilaku engine — observasi murni.

Definisi terkunci (jangan diubah tanpa eval user; lihat
docs/preregister_nochase_ath_1711.md):
  G1: price >= 0.90 * peak_berjalan   (dd > -10%)
  G2: price >= SMA3 token sendiri
  G3: vol_ratio terakhir > 1.5
  would_skip = G1 AND G2 AND G3

Aktivasi gate butuh (terkunci): n>=30 cohort baru, PF<1.0, OOS konsisten, keputusan user.

Usage:
  python scripts/nca_probe.py --journal logs/regime_journal.csv [--out logs/nca_probe.jsonl]
"""
import argparse
import csv
import json
import os
import sys
from collections import defaultdict

G1_DD_THRESHOLD = 0.90   # price/peak >= 0.90
G3_VOL_RATIO = 1.5       # vol_ratio > 1.5
SMA_FAST = 3


def sma(vals, n):
    if len(vals) < n:
        return None
    return sum(vals[-n:]) / n


def probe_events(rows):
    px = defaultdict(list)
    vr_hist = defaultdict(list)
    for row in rows:
        tok = row["token"]
        try:
            price = float(row["price"])
        except (TypeError, ValueError):
            price = None
        try:
            vr = float(row["vol_ratio"])
        except (TypeError, ValueError):
            vr = None

        rec = None
        if row["event_kind"] == "BUY":
            hist = [p for _, p in px[tok]] + ([price] if price else [])
            peak = max(hist) if hist else None
            fast = sma(hist, SMA_FAST)
            g1 = bool(peak and price and price >= G1_DD_THRESHOLD * peak)
            g2 = bool(fast and price and price >= fast)
            last_vr = vr_hist[tok][-1][1] if vr_hist[tok] else None
            g3 = bool(last_vr is not None and last_vr > G3_VOL_RATIO)
            rec = {
                "ts": float(row["ts"]),
                "token": tok,
                "symbol": row.get("symbol", ""),
                "price": price,
                "peak": peak,
                "dd_pct": round(100 * (price - peak) / peak, 2) if (price and peak) else None,
                "above_sma3": g2,
                "vol_ratio": last_vr if last_vr is not None else vr,
                "g1": g1, "g2": g2, "g3": g3,
                "gate_hit": g1 and g2 and g3,
                "would_skip": g1 and g2 and g3,
            }
        # update history AFTER scoring this event (point-in-time)
        if price:
            px[tok].append((float(row["ts"]), price))
        if vr is not None:
            vr_hist[tok].append((float(row["ts"]), vr))
        yield rec


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--journal", default="logs/regime_journal.csv")
    ap.add_argument("--out", default="logs/nca_probe.jsonl")
    ap.add_argument("--dry", action="store_true", help="cetak ringkasan, tanpa tulis file")
    args = ap.parse_args()

    if not os.path.exists(args.journal):
        print(f"ERROR: journal not found: {args.journal}", file=sys.stderr)
        return 1

    with open(args.journal, encoding="utf-8", errors="replace") as f:
        rows = list(csv.DictReader(f))

    n_buy = 0
    n_skip = 0
    out_f = None if args.dry else open(args.out, "a", encoding="utf-8")
    try:
        for rec in probe_events(rows):
            if rec is None:
                continue
            n_buy += 1
            n_skip += 1 if rec["would_skip"] else 0
            if out_f:
                out_f.write(json.dumps(rec) + "\n")
    finally:
        if out_f:
            out_f.close()

    print(f"BUY probed: {n_buy} | would_skip (gate hit): {n_skip}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
