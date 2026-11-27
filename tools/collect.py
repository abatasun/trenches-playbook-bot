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
import statistics
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from trenches.config import TrenchesConfig
from trenches.data import _http_json, gecko_trending_pools, gecko_pool_snapshot, DataSourceError

SLEEP_S = 8.0  # throttle publik: ~10 call/min — jangan agresif (429)
MIN_SAVE_ROWS = int(os.environ.get("MIN_SAVE_ROWS", "60") or 60)  # [K189c]
_LOCK_FH = None  # [K189] pegangan lock single-instance
MAX_RETRY = 4


def _out_dir(network: str = "solana") -> Path:
    if network == "solana":
        return Path(__file__).resolve().parent.parent / "data" / "pools"
    return Path(__file__).resolve().parent.parent / "data" / f"{network}_pools"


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
                aggregate: int = 1, limit: int = 1000,
                token_address: str | None = None,
                prefer: str = "gecko") -> list[list]:
    """ohlcv_list: [[ts, open, high, low, close, volume], ...] (desc by ts).

    NOTE: API membatasi limit maksimum 1000 (HTTP 400 kalau lebih).
    Fallback: kalau Gecko rate-limited, coba GMGN kline (kuota terpisah) —
    butuh token_address (bukan pool address) supplied by caller.
    """
    net = cfg.network if hasattr(cfg, 'network') else 'solana'
    # [K189 27/11] prefer=gmgn: candle langsung dari gmgn-cli (kuota terpisah,
    # headroom ~98%) supaya tidak menyentuh jatah Gecko yang dipakai lane live.
    if prefer == "gmgn" and token_address:
        from trenches.gmgn_kline import gmgn_kline
        chain_map = {"robinhood": "robinhood", "solana": "sol"}
        rows = gmgn_kline(token_address, chain_map.get(net, net),
                          resolution="1h", max_candles=limit)
        if rows:
            return sorted(rows, key=lambda r: -r[0])
        raise DataSourceError(f"gmgn kline kosong utk {token_address[:10]}")
    url = f"{cfg.geckoterminal_base}/networks/{net}/pools/{pool}/ohlcv/{timeframe}?aggregate={aggregate}&limit={limit}"
    try:
        payload = _get_with_backoff(url)
        return payload["data"]["attributes"]["ohlcv_list"]
    except Exception:
        if not token_address:
            print(f"    GMGN fallback skip: token_address tidak tersedia")
            raise
        try:
            from trenches.gmgn_kline import gmgn_kline
            chain_map = {"robinhood": "robinhood", "solana": "sol"}
            gchain = chain_map.get(net, net)
            rows = gmgn_kline(token_address, gchain, resolution="1h", max_candles=limit)
            if rows:
                print(f"    GMGN kline fallback OK: {len(rows)} candle")
                return sorted(rows, key=lambda r: -r[0])  # desc sesuai format Gecko
        except Exception as e2:
            print(f"    GMGN fallback gagal: {str(e2)[:80]}")
        raise


def save_pool(pool: str, ohlcv: list[list], extra: dict, network: str = "solana") -> Path:
    out = _out_dir(network)
    out.mkdir(parents=True, exist_ok=True)
    path = out / f"{pool}.csv"
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["ts", "open", "high", "low", "close", "volume_usd"])
        for row in sorted(ohlcv, key=lambda r: r[0]):  # ascending
            w.writerow(row)
    return path


def _is_reclaim_candidate(ohlcv: list[list], min_pump_pct: float = 100.0,
                          min_volume_usd: float = 2_000.0) -> tuple[bool, dict]:
    """Filter Post-Pump Reclaim eligibility (playbook Step 1-2).

    Kandidat valid = yang:
      1. Pernah PUMP >= min_pump_pct dari harga awal (proof of demand)
      2. Lalu RETRACE (ada penurunan setelah peak)
      3. Bukan stable coin (volume memadai)

    Returns (eligible, meta). ohlcv = [[ts,o,h,l,c,vol]...] ascending.
    """
    if not ohlcv:
        return False, {}
    closes = [r[4] for r in ohlcv]
    vols = [r[5] for r in ohlcv]
    start = closes[0]
    if start <= 0:
        return False, {}
    peak = max(closes)
    peak_idx = closes.index(peak)
    pump_pct = (peak - start) / start * 100
    # retrace setelah peak
    has_retrace = peak_idx < len(closes) - 3 and closes[-1] < peak * 0.8
    # volume
    median_vol = statistics.median(vols) if vols else 0
    meta = {
        "pump_pct": pump_pct,
        "peak": peak,
        "retrace": has_retrace,
        "median_vol": median_vol,
    }
    eligible = pump_pct >= min_pump_pct and has_retrace and median_vol >= min_volume_usd
    return eligible, meta


def _dex_pool_for_token(token: str) -> str | None:
    """[K189] pool address (pair likuiditas terbesar) untuk satu token — DexScreener."""
    payload = _get_with_backoff(
        f"https://api.dexscreener.com/latest/dex/tokens/{token}")
    pairs = [p for p in (payload.get("pairs") or [])
             if (p.get("chainId") or "") == "solana"]
    if not pairs:
        return None
    best = max(pairs, key=lambda p: float((p.get("liquidity") or {}).get("usd") or 0))
    return best.get("pairAddress")


def discover_gmgn(limit: int = 30, interval: str = "6h",
                  min_mcap: float = 0.0, min_liq: float = 0.0) -> list[str]:
    """[K189] Discovery tanpa Gecko: gmgn-cli market trending -> pool address.

    Kuota: 1 call gmgn (5 req/5s) + 1 call DexScreener per token.
    interval 6h/24h dipakai supaya pool sudah punya riwayat (1h = peluncuran baru).
    """
    import json as _json
    import shutil
    import subprocess
    exe = shutil.which("gmgn-cli") or shutil.which("gmgn-cli.cmd")
    if not exe:
        raise DataSourceError("gmgn-cli tidak ditemukan di PATH")
    cmd = [exe, "market", "trending", "--chain", "sol",
           "--interval", interval, "--limit", str(limit), "--raw"]
    if min_mcap > 0:
        cmd += ["--min-marketcap", str(int(min_mcap))]
    if min_liq > 0:
        cmd += ["--min-liquidity", str(int(min_liq))]
    out = subprocess.run(cmd, capture_output=True, text=True, timeout=180, shell=False)
    if out.returncode != 0:
        raise DataSourceError(f"gmgn trending gagal: {out.stderr[:120]}")
    rows = (_json.loads(out.stdout).get("data") or {}).get("rank") or []
    pools = []
    for r in rows:
        tok = r.get("address")
        if not tok:
            continue
        try:
            pool_id = _dex_pool_for_token(tok)
        except DataSourceError:
            pool_id = None
        if pool_id:
            pools.append(pool_id)
        time.sleep(0.5)
    return pools


def _dex_pair(pool: str) -> dict:
    """[K189 27/11] Metadata pool via DexScreener (kuota terpisah dari Gecko).

    Returns {token, price, liquidity} — dipakai collector supaya tidak
    bergantung pada 1 call Gecko per pool (jatah Gecko sudah habis oleh lane live).
    """
    url = f"https://api.dexscreener.com/latest/dex/pairs/solana/{pool}"
    payload = _get_with_backoff(url)
    pr = payload.get("pair") or (payload.get("pairs") or [None])[0]
    if not pr:
        raise DataSourceError(f"dexscreener: pair {pool[:10]} tidak ada")
    return {
        "token": (pr.get("baseToken") or {}).get("address"),
        "price": float(pr.get("priceUsd") or 0),
        "liquidity": float((pr.get("liquidity") or {}).get("usd") or 0),
    }


def collect_one(cfg: TrenchesConfig, pool: str, tf: str = "hour", agg: int = 1,
                filter_candidate: bool = True, prefer: str = "gecko",
                snapshot_source: str = "gecko") -> dict:
    """Collect satu pool -> {path, rows, extra_meta}. Throttled + backoff.

    Kalau filter_candidate True dan pool TIDAK eligible sebagai kandidat
    Post-Pump Reclaim -> file TIDAK disimpan (return path=None).
    """
    net = cfg.network if hasattr(cfg, 'network') else 'solana'
    if snapshot_source == "dexscreener":
        d = _dex_pair(pool)
        snap_liq, tok_addr = d["liquidity"], d["token"]
        price0 = d["price"]
    else:
        url = f"{cfg.geckoterminal_base}/networks/{net}/pools/{pool}"
        payload = _get_with_backoff(url)
        a = payload["data"]["attributes"]
        snap_liq = float(a.get("reserve_in_usd") or 0)
        price0 = float(a.get("base_token_price_usd") or 0)
        # base token address dari relationships — tanpa call tambahan
        bt_id = (payload.get("data", {}).get("relationships", {})
                 .get("base_token", {}).get("data", {}).get("id") or "")
        tok_addr = bt_id.split("_", 1)[1] if "_" in bt_id else None
    time.sleep(SLEEP_S if snapshot_source != "dexscreener" else 1.0)
    ohlcv = fetch_ohlcv(cfg, pool, tf, agg, token_address=tok_addr, prefer=prefer)
    time.sleep(SLEEP_S if prefer != "gmgn" else 1.5)

    eligible, meta = _is_reclaim_candidate(ohlcv)
    if len(ohlcv) < MIN_SAVE_ROWS:
        # [K189c] Pool baru (2-3 bar) belum bisa diklasifikasi mesin; jangan
        # kotori universe — collector jalan lagi 20 menit, nanti ikut begitu tua.
        return {"pool": pool, "rows": len(ohlcv), "path": None,
                "price": price0,
                "liquidity": snap_liq, "eligible": False,
                "meta": dict(meta or {}, reason="too_few_bars")}
    if filter_candidate and not eligible:
        return {"pool": pool, "rows": len(ohlcv), "path": None,
                "price": price0,
                "liquidity": snap_liq, "eligible": False, "meta": meta}

    path = save_pool(pool, ohlcv, {}, network=net)
    return {"pool": pool, "rows": len(ohlcv), "path": str(path),
            "price": price0,
            "liquidity": snap_liq, "eligible": True, "meta": meta}


def collect_many(cfg: TrenchesConfig, pools: list[str], tf: str = "hour", agg: int = 1,
                 filter_candidate: bool = True, prefer: str = "gecko",
                 snapshot_source: str = "gecko") -> list[dict]:
    from trenches.data import RateLimitError
    out = []
    for pool in pools:
        try:
            res = collect_one(cfg, pool, tf, agg, filter_candidate, prefer=prefer,
                              snapshot_source=snapshot_source)
            if filter_candidate and not res.get("eligible"):
                m = res.get("meta", {})
                print(f"  FILTER {pool[:12]}... pump={m.get('pump_pct', 0):.0f}% "
                      f"retrace={m.get('retrace')} vol=${m.get('median_vol', 0):,.0f} — bukan kandidat reclaim")
                continue
            out.append(res)
            print(f"  OK {pool[:12]}... rows={res['rows']} liq=${res['liquidity']:,.0f} -> {res['path']}")
        except RateLimitError as e:
            print(f"  SKIP {pool[:12]}... RATE LIMIT habis setelah retry ({e}) — coba lagi nanti")
        except (DataSourceError, KeyError) as e:
            # 404/network — inilah "missing data" survivorship bias
            print(f"  MISS {pool[:12]}... ({e}) — token kemungkinan mati/delisted, TIDAK masuk sampel")
        time.sleep(SLEEP_S)
    return out


def _single_instance_guard(lock_name: str = "collect_gmgn") -> None:
    """[K189 27/11] Named mutex (atomik) supaya collector tidak dobel saat overlap."""
    from trenches.instancelock import acquire
    acquire(lock_name, "collector")


def main() -> int:
    _single_instance_guard()
    import argparse
    parser = argparse.ArgumentParser(description="Collect historical OHLCV untuk pool")
    parser.add_argument("--network", default="solana", help="geckoterminal network id (solana/robinhood/base)")
    parser.add_argument("--pools", nargs="*", default=[], help="alamat pool (atau kosong = trending)")
    parser.add_argument("--n-trending", type=int, default=10, help="jumlah pool trending kalau --pools kosong")
    parser.add_argument("--tf", default="hour", choices=["hour", "minute", "day"])
    parser.add_argument("--agg", type=int, default=1)
    parser.add_argument("--no-filter", action="store_true",
                        help="nonaktifkan filter kandidat Post-Pump Reclaim (simpan semua pool)")
    parser.add_argument("--kline-source", default="gecko", choices=["gecko", "gmgn"],
                        help="sumber candle: gecko (OHLCV API) atau gmgn (cli, kuota terpisah)")
    parser.add_argument("--snapshot-source", default="gecko", choices=["gecko", "dexscreener"],
                        help="sumber metadata pool: gecko atau dexscreener (kuota terpisah)")
    parser.add_argument("--discover", default="gecko", choices=["gecko", "gmgn"],
                        help="sumber discovery pool: gecko trending atau gmgn trending")
    parser.add_argument("--trend-interval", default="6h")
    parser.add_argument("--min-mcap", type=float, default=0.0)
    parser.add_argument("--min-liq", type=float, default=0.0)
    args = parser.parse_args()

    cfg = TrenchesConfig.from_settings(network=args.network)
    out_dir = _out_dir(args.network)
    print(f"⚠️  SURVIVORSHIP WARNING: data ini hanya pool yang masih terindeks.")
    print(f"    Token mati tidak ada historisnya -> backtest overstate edge.\n")

    pools = args.pools
    if not pools:
        if args.discover == "gmgn":
            print(f"Discovery GMGN (tanpa Gecko): {args.n_trending} token trending...")
            pools = discover_gmgn(args.n_trending, args.trend_interval,
                                  args.min_mcap, args.min_liq)
            print(f"  {len(pools)} pool ditemukan (lewat DexScreener).")
        else:
            print(f"Mengambil {args.n_trending} pool trending {args.network}...")
            url = f"{cfg.geckoterminal_base}/networks/{args.network}/trending_pools?page=1"
            payload = _get_with_backoff(url)
            pools = [p["id"].split("_")[-1] for p in payload["data"][: args.n_trending]]
            print(f"  {len(pools)} pool ditemukan.")

    results = collect_many(cfg, pools, args.tf, args.agg,
                           filter_candidate=not args.no_filter,
                           prefer=args.kline_source,
                           snapshot_source=args.snapshot_source)
    print(f"\nSelesai: {len(results)} pool tersimpan di {out_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
