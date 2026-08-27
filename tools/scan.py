"""Live scan — trending pools Solana, jalankan state machine + wallet layer.

Pipeline (data-source isolation: semua HTTP lewat data.py):
  1. Ambil N trending pools dari GeckoTerminal
  2. Untuk tiap pool: ambil OHLCV historis (dari data/pools/<addr>.csv kalau
     sudah di-collect, ATAU fetch fresh + simpan)
  3. Ambil snapshot likuiditas & (opsional) wallet layer dari Birdeye
  4. Replay machine atas history + snapshot terkini -> lapor state/entry

⚠️ LOOK-AHEAD: holder/top-10 Birdeye = snapshot SAAT INI (bukan historis).
   Dipakai HANYA pada bar snapshot terkini (titik evaluasi sekarang), BUKAN
   di-replay ke seluruh history. Jadi wallet layer valid utk live scan,
   TIDAK utk backtest historis.

Tanpa BIRDEYE_API_KEY -> wallet layer di-lewati (TIDAK memblokir entry).
Rate limit Gecko ~10/min, throttle 8s antar panggilan.
"""
from __future__ import annotations

import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from trenches.config import TrenchesConfig
from trenches.machine import PostPumpReclaimMachine, MachineState, EventKind
from trenches.candlefeed import load_ohlcv_csv, attach_snapshot_liquidity
from trenches.gmgn import gmgn_security, GmgnSecurity
from trenches.data import (
    _http_json, DataSourceError, RateLimitError,
    gecko_trending_pools, gecko_pool_snapshot, gecko_pool_token_address,
    birdeye_token_overview, birdeye_token_holders,
)

POOLS_DIR = Path(__file__).resolve().parent.parent / "data" / "pools"
SLEEP_S = 8.0


def _sleep():
    time.sleep(SLEEP_S)


def pool_history(cfg: TrenchesConfig, pool: str) -> tuple[list, float]:
    """Ambil OHLCV historis: pakai CSV kalau sudah ada, else fetch fresh + simpan.

    Returns (snapshots, liquidity_now). Liquidity 0 utk CSV (unknown).
    """
    csv = POOLS_DIR / f"{pool}.csv"
    if csv.exists():
        snaps = load_ohlcv_csv(csv)
        return snaps, 0.0
    # fetch fresh (reuse collect logic tanpa double-call pool)
    url = f"{cfg.geckoterminal_base}/networks/solana/pools/{pool}/ohlcv/hour?aggregate=1&limit=1000"
    payload = _http_json(url)
    ohlcv = payload["data"]["attributes"]["ohlcv_list"]
    import csv as _csv
    POOLS_DIR.mkdir(parents=True, exist_ok=True)
    with open(csv, "w", newline="", encoding="utf-8") as f:
        w = _csv.writer(f)
        w.writerow(["ts", "open", "high", "low", "close", "volume_usd"])
        for row in sorted(ohlcv, key=lambda r: r[0]):
            w.writerow(row)
    return load_ohlcv_csv(csv), 0.0


def wallet_snapshot(cfg: TrenchesConfig, pool: str) -> dict:
    """Ambil wallet layer (Birdeye) kalau key ada. Returns {} kalau tidak."""
    if not os.environ.get("BIRDEYE_API_KEY"):
        return {"available": False, "reason": "no BIRDEYE_API_KEY"}
    try:
        token = gecko_pool_token_address(cfg, pool)
        _sleep()
        if not token:
            return {"available": False, "reason": "token address not found"}
        ov = birdeye_token_overview(cfg, token)
        _sleep()
        holders = birdeye_token_holders(cfg, token, limit=10)
        _sleep()
        top10 = sum(float(h.get("percent") or 0) for h in holders) if holders else None
        return {
            "available": True,
            "token": token,
            "holders": ov.holders,
            "top10_concentration": top10,
            "top_holders": len(holders),
        }
    except (DataSourceError, RateLimitError) as e:
        return {"available": False, "reason": str(e)}


def gmgn_security_snapshot(cfg: TrenchesConfig, pool: str) -> dict:
    """Ambil GMGN security layer (butuh gmgn-cli + GMGN_API_KEY). Returns {} kalau tidak."""
    try:
        token = gecko_pool_token_address(cfg, pool)
        _sleep()
        if not token:
            return {"available": False, "reason": "token address not found"}
        s: GmgnSecurity = gmgn_security(token)
        _sleep()
        return {
            "available": True,
            "token": token,
            "security": {
                "is_honeypot": s.is_honeypot,
                "rug_ratio": s.rug_ratio,
                "sell_tax": s.sell_tax,
                "top10_holder_rate": s.top10_holder_rate,
                "renounced_mint": s.renounced_mint,
                "renounced_freeze": s.renounced_freeze,
                "smart_degen_count": s.smart_degen_count,
                "bundler_rate": s.bundler_rate,
                "rat_trader_rate": s.rat_trader_rate,
            },
        }
    except (DataSourceError, RateLimitError) as e:
        return {"available": False, "reason": str(e)}


def scan(cfg: TrenchesConfig, limit: int) -> int:
    try:
        payload = _http_json(f"{cfg.geckoterminal_base}/networks/solana/trending_pools?page=1")
        pool_ids = [p["id"].split("_")[-1] for p in payload["data"][:limit]]
    except (DataSourceError, RateLimitError) as e:
        print(f"FAIL fetch trending: {e}")
        return 1
    print(f"Scan {len(pool_ids)} trending pools (wallet layer: "
          f"{'ON' if os.environ.get('BIRDEYE_API_KEY') else 'OFF'})\n")

    print(f"  {'pool':<14} {'state':<12} {'buys':<4} {'entry?':<6} {'wallet':<18}")
    for pool_id in pool_ids:
        try:
            snaps, _ = pool_history(cfg, pool_id)
            _sleep()
            snap_now = gecko_pool_snapshot(cfg, pool_id)
            _sleep()
            wl = wallet_snapshot(cfg, pool_id)
            _sleep()
            gm = gmgn_security_snapshot(cfg, pool_id)

            # replay history, lalu evaluasi state terkini dgn wallet layer
            machine = PostPumpReclaimMachine(pool_id, cfg)
            for s in snaps:
                machine.step(s)
            # bar terkini + wallet + gmgn
            kwargs = {}
            if wl.get("available"):
                kwargs.update(
                    holders=wl.get("holders"),
                    top10_concentration=wl.get("top10_concentration"),
                )
            if gm.get("available"):
                kwargs["gmgn_security"] = gm["security"]
            if kwargs:
                snap_now = snap_now.__class__(
                    ts=snap_now.ts or (snaps[-1].ts + 300 if snaps else 0),
                    price_usd=snap_now.price_usd,
                    volume_usd=snap_now.volume_usd,
                    liquidity_usd=snap_now.liquidity_usd,
                    **kwargs,
                )
            machine.step(snap_now)

            buys = sum(1 for e in machine.metrics.transitions if "entry" in e.lower())
            blocked = any("wallet=True" in t or "gmgn=True" in t for t in machine.metrics.transitions)
            parts = []
            if wl.get("available"):
                parts.append(f"h={wl.get('holders')} t10={wl.get('top10_concentration')}")
            else:
                parts.append("wallet=off")
            if gm.get("available"):
                g = gm["security"]
                parts.append(f"rug={g.get('rug_ratio')}")
            else:
                parts.append("gmgn=off")
            print(f"  {pool_id[:14]:<14} {machine.state.name:<12} {buys:<4} "
                  f"{'BLOCK' if blocked else '-':<6} {','.join(parts):<18}")
        except (DataSourceError, RateLimitError) as e:
            print(f"  {pool_id[:14]:<14} ERROR {e}")
        time.sleep(SLEEP_S)
    return 0


def main() -> int:
    import argparse
    parser = argparse.ArgumentParser(description="Live scan trending pools Solana")
    parser.add_argument("--limit", type=int, default=10)
    args = parser.parse_args()
    return scan(TrenchesConfig(), args.limit)


if __name__ == "__main__":
    raise SystemExit(main())
