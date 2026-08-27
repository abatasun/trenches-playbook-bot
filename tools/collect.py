"""Data collector — unduh OHLCV historis pool Solana dari GeckoTerminal.

⚠️ INTEGRITY WARNING (survivorship bias):
GeckoTerminal hanya menyediakan pool yang MASIH terindeks. Token yang mati
(delisted / liquidity hilang) TIDAK tersedia historisnya. Backtest dari data
ini SECARA STRUKTURAL overstate edge — mayoritas kegagalan tidak ada di sampel.
Baca ini sebagai data "apa yang bertahan", BUKAN sampel acak semua launch.

Rate limit public API ~30 req/min -> wajib throttle antar panggilan.
Output: data/pools/<address>.csv (format: ts,open,high,low,close,volume_usd)
"""
from __future__ import annotations

import csv
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from trenches.config import TrenchesConfig
from trenches.data import _http_json, gecko_trending_pools, gecko_pool_snapshot, DataSourceError

OUT_DIR = Path(__file__).resolve().parent.parent / "data" / "pools"
SLEEP_S = 8.0  # throttle publik: ~10 call/min — jangan agresif (429)
MAX_RETRY = 4


def _get_with_backoff(url: str, timeout: int = 20):
    """GET dengan retry exponential backoff pada 429."""
    from trenches.data import _http_json, RateLimitError
    wait = 10.0
    for attempt in range(MAX_RETRY):
        try:
            return _http_json(url, timeout=timeout)
        except RateLimitError as e:
            if attempt == MAX_RETRY - 1:
                raise
            print(f"    429 — retry dalam {wait:.0f}s (attempt {attempt + 1}/{MAX_RETRY})")
            time.sleep(wait)
            wait *= 2


def fetch_ohlcv(cfg: TrenchesConfig, pool: str, timeframe: str = "hour",
                aggregate: int = 1, limit: int = 1000) -> list[list]:
    """ohlcv_list: [[ts, open, high, low, close, volume], ...] (desc by ts).

    NOTE: API membatasi limit maksimum 1000 (HTTP 400 kalau lebih).
    """
    url = f"{cfg.geckoterminal_base}/networks/solana/pools/{pool}/ohlcv/{timeframe}?aggregate={aggregate}&limit={limit}"
    payload = _get_with_backoff(url)
    return payload["data"]["attributes"]["ohlcv_list"]


def save_pool(pool: str, ohlcv: list[list], extra: dict) -> Path:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    path = OUT_DIR / f"{pool}.csv"
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["ts", "open", "high", "low", "close", "volume_usd"])
        for row in sorted(ohlcv, key=lambda r: r[0]):  # ascending
            w.writerow(row)
    return path


def collect_one(cfg: TrenchesConfig, pool: str, tf: str = "hour", agg: int = 1) -> dict:
    """Collect satu pool -> {path, rows, extra_meta}. Throttled + backoff."""
    url = f"{cfg.geckoterminal_base}/networks/solana/pools/{pool}"
    payload = _get_with_backoff(url)
    a = payload["data"]["attributes"]
    snap_liq = float(a.get("reserve_in_usd") or 0)
    time.sleep(SLEEP_S)
    ohlcv = fetch_ohlcv(cfg, pool, tf, agg)
    time.sleep(SLEEP_S)
    path = save_pool(pool, ohlcv, {})
    return {"pool": pool, "rows": len(ohlcv), "path": str(path),
            "price": float(a.get("base_token_price_usd") or 0), "liquidity": snap_liq}


def collect_many(cfg: TrenchesConfig, pools: list[str], tf: str = "hour", agg: int = 1) -> list[dict]:
    from trenches.data import RateLimitError
    out = []
    for pool in pools:
        try:
            res = collect_one(cfg, pool, tf, agg)
            out.append(res)
            print(f"  OK {pool[:12]}... rows={res['rows']} liq=${res['liquidity']:,.0f} -> {res['path']}")
        except RateLimitError as e:
            print(f"  SKIP {pool[:12]}... RATE LIMIT habis setelah retry ({e}) — coba lagi nanti")
        except (DataSourceError, KeyError) as e:
            # 404/network — inilah "missing data" survivorship bias
            print(f"  MISS {pool[:12]}... ({e}) — token kemungkinan mati/delisted, TIDAK masuk sampel")
        time.sleep(SLEEP_S)
    return out


def main() -> int:
    import argparse
    parser = argparse.ArgumentParser(description="Collect historical OHLCV untuk pool Solana")
    parser.add_argument("--pools", nargs="*", default=[], help="alamat pool (atau kosong = trending)")
    parser.add_argument("--n-trending", type=int, default=10, help="jumlah pool trending kalau --pools kosong")
    parser.add_argument("--tf", default="hour", choices=["hour", "minute", "day"])
    parser.add_argument("--agg", type=int, default=1)
    args = parser.parse_args()

    cfg = TrenchesConfig()
    print("⚠️  SURVIVORSHIP WARNING: data ini hanya pool yang masih terindeks.")
    print("    Token mati tidak ada historisnya -> backtest overstate edge.\n")

    pools = args.pools
    if not pools:
        print(f"Mengambil {args.n_trending} pool trending Solana...")
        payload = _get_with_backoff(f"{cfg.geckoterminal_base}/networks/solana/trending_pools?page=1")
        pools = [p["id"].split("_")[-1] for p in payload["data"][: args.n_trending]]
        print(f"  {len(pools)} pool ditemukan.")

    results = collect_many(cfg, pools, args.tf, args.agg)
    print(f"\nSelesai: {len(results)} pool tersimpan di {OUT_DIR}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
