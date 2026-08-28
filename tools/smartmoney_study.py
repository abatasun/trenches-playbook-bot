"""Smart Money Predictive-Value Study (v2).

Uji apakah "smart money beli token X" punya nilai prediktif (token
berkinerja lebih baik ke depan daripada baseline).

v1 punya 3 cacat metodologi (ditemukan 2026-08-28):
  1. Tidak ada filter ukuran trade -> median buy hanya $53-105 (debu,
     bukan smart money sungguhan) menyamarkan sinyal.
  2. Baseline survivorship + window mismatch: baseline dihitung dari
     CSV pool (return 11-1000 jam, campur) vs token SM 12 jam.
  3. Duplikasi: beberapa trade di feed = token sama -> sampel berkorelasi.

v2:
  - Snapshot floor $100 (data tidak dibuang); segmentasi ukuran ($500)
    dan lag dilakukan saat eval, median-based verdict.
  - Agregasi per token (jumlah trade, max amount).
  - Baseline matched: harga SEMUA pool tracked di T0 yang sama,
    forward return dihitung dengan window yang sama persis.
  - Catat lag sinyal (snap_ts - trade_ts) utk uji hipotesis feed lagging.
  - Segmentasi hasil: ukuran trade & lag.

Forward-return:
  1. --snapshot  : harga T0 token SM + token baseline -> data/smartmoney_study/
  2. --eval      : harga sekarang -> return SM vs baseline (window sama)
  3. Verdict hanya sah kalau baseline tercatat (snapshot v2).

Contoh:
  python tools/smartmoney_study.py --snapshot
  python tools/smartmoney_study.py --eval --min-age 43200
"""
from __future__ import annotations

import csv
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

STUDY_DIR = ROOT / "data" / "smartmoney_study"
POOLS_DIR = ROOT / "data" / "pools"
BASELINE_CACHE = STUDY_DIR / "baseline_tokens.json"

SNAPSHOT_VERSION = 2
SNAPSHOT_FLOOR = 100.0      # $ — floor capture; segmentasi ukuran di EVAL time
SEGMENT_BIG = 500.0         # $ — ambang "buy bermakna" saat eval
MAX_TOKENS_PER_SNAP = 40     # rate limit Birdeye
MAX_BASELINE = 40
BASELINE_RESOLVE_PER_RUN = 15  # gecko free tier ~30 req/min — jangan nekat


def _price_now(token_addr: str) -> float | None:
    from dotenv import load_dotenv
    load_dotenv(ROOT / ".env")
    from trenches.config import TrenchesConfig
    from trenches.data import birdeye_token_overview, DataSourceError, RateLimitError
    try:
        ov = birdeye_token_overview(TrenchesConfig(), token_addr)
        return ov.price_usd or None
    except (DataSourceError, RateLimitError):
        return None


# ────────────────────────────────
# Pure helpers (unit-testable)
# ────────────────────────────────

def aggregate_buys(buys: list[dict], min_amount: float) -> list[dict]:
    """Agregasi trade per token: 1 baris = 1 token (max_amount >= min_amount).

    Input: list trade {token, symbol, amount_usd, maker, trade_ts}.
    Output: list token {token, symbol, n_buys, max_amount_usd, total_amount_usd,
    last_trade_ts} — diurutkan max_amount terbesar dulu.
    Token lolos = max trade-nya >= min_amount (keputusan per TOKEN, bukan per
    trade — 1 buy besar + beberapa kecil tetap dihitung utuh).
    """
    agg: dict[str, dict] = {}
    for t in buys:
        # terima dua bentuk key: dict hasil normalisasi ("token"/"trade_ts")
        # maupun dataclass __dict__ ("token_address"/"timestamp")
        key = (t.get("token") or t.get("token_address") or "").strip()
        if not key:
            continue
        ts_val = int(t.get("trade_ts") or t.get("timestamp") or 0)
        a = agg.setdefault(key, {"token": key, "symbol": t.get("symbol") or "?",
                                 "n_buys": 0, "max_amount_usd": 0.0,
                                 "total_amount_usd": 0.0, "last_trade_ts": 0})
        a["n_buys"] += 1
        amt = float(t.get("amount_usd") or 0)
        a["max_amount_usd"] = max(a["max_amount_usd"], amt)
        a["total_amount_usd"] += amt
        a["last_trade_ts"] = max(a["last_trade_ts"], ts_val)
    return sorted((a for a in agg.values() if a["max_amount_usd"] >= min_amount),
                  key=lambda x: -x["max_amount_usd"])


def forward_returns(rows: list[dict]) -> dict:
    """Statistik return dari list {ret_pct}."""
    rets = [r["ret_pct"] for r in rows]
    if not rets:
        return {"n": 0, "avg": 0.0, "median": 0.0, "win": 0}
    s = sorted(rets)
    med = s[len(s) // 2] if len(s) % 2 else (s[len(s) // 2 - 1] + s[len(s) // 2]) / 2
    return {"n": len(rets), "avg": sum(rets) / len(rets), "median": med,
            "win": sum(1 for x in rets if x > 0)}


def verdict_delta(sm: dict, base: dict) -> str:
    """Verdict hanya dari MEDIAN (robust thd 1 token 10x yang menyeret avg)."""
    if base["n"] == 0 or sm["n"] == 0:
        return "⚠️ baseline/SM kosong — verdict belum sah"
    delta = sm["median"] - base["median"]
    if delta > 5 and sm["win"] / sm["n"] >= 0.5:
        return f"✅ EDGE POSITIF (median {delta:+.1f}%)"
    if delta < -5:
        return f"❌ TIDAK ADA EDGE (median {delta:+.1f}%)"
    return f"⚠️ NETRAL (median {delta:+.1f}% — butuh n lebih besar)"


# ────────────────────────────────
# Baseline universe (cached)
# ────────────────────────────────

def _baseline_token_map(refresh: bool = False) -> dict[str, str]:
    """pool CSV stem -> token address (cache di baseline_tokens.json).

    Resolve maksimal BASELINE_RESOLVE_PER_RUN pool baru per run — cache
    akumulatif, nyisa dikerjakan snapshot berikutnya (gecko rate limit).
    """
    from dotenv import load_dotenv
    load_dotenv(ROOT / ".env")
    STUDY_DIR.mkdir(parents=True, exist_ok=True)
    cache: dict[str, str] = {}
    if BASELINE_CACHE.exists() and not refresh:
        try:
            cache = json.loads(BASELINE_CACHE.read_text(encoding="utf-8"))
        except Exception:
            cache = {}
    pools = sorted(POOLS_DIR.glob("*.csv"), key=lambda p: -p.stat().st_mtime)
    pools = pools[:MAX_BASELINE]
    missing = [p for p in pools if p.stem not in cache]
    if missing:
        from trenches.config import TrenchesConfig
        from trenches.data import gecko_pool_token_address
        cfg = TrenchesConfig()
        for p in missing[:BASELINE_RESOLVE_PER_RUN]:
            try:
                addr = gecko_pool_token_address(cfg, p.stem, network="solana")
            except Exception:
                addr = None
            if addr:
                cache[p.stem] = addr
            time.sleep(2.5)
        BASELINE_CACHE.write_text(json.dumps(cache, indent=1), encoding="utf-8")
    return cache


def _snapshot_baseline_prices(token_map: dict[str, str]) -> list[dict]:
    """Harga T0 semua token baseline (Birdeye, sleep 1s/call)."""
    rows = []
    for stem, addr in token_map.items():
        px = _price_now(addr)
        time.sleep(1)
        if px and px > 0:
            rows.append({"pool": stem, "token": addr, "snap_price": px})
    return rows


# ────────────────────────────────
# Snapshot
# ────────────────────────────────

def snapshot_smartmoney(min_amount: float = SNAPSHOT_FLOOR) -> int:
    """Snapshot v2: buys SM (>=min_amount floor capture) + harga baseline T0 sama.

    Floor rendah (default $100) supaya data tidak hilang — segmentasi ukuran
    dilakukan saat eval (SEGMENT_BIG).
    """
    from dotenv import load_dotenv
    from trenches.gmgn import gmgn_smartmoney_feed
    load_dotenv(ROOT / ".env")
    STUDY_DIR.mkdir(parents=True, exist_ok=True)

    trades = gmgn_smartmoney_feed(chain="sol")
    buys = [t.__dict__ if hasattr(t, "__dict__") else dict(t)
            for t in trades if t.side == "buy"]
    tokens = aggregate_buys(buys, min_amount)
    ts = int(time.time())

    sm_rows = []
    for a in tokens[:MAX_TOKENS_PER_SNAP]:
        px = _price_now(a["token"])
        time.sleep(1)
        if px is None or px <= 0:
            continue
        sm_rows.append({**a, "snap_price": px,
                        "lag_min": max(0, (ts - a["last_trade_ts"]) // 60)})

    base_rows = _snapshot_baseline_prices(_baseline_token_map())
    path = STUDY_DIR / f"snapshot_{ts}.json"
    path.write_text(json.dumps(
        {"v": SNAPSHOT_VERSION, "ts": ts, "min_amount": min_amount,
         "sm": sm_rows, "baseline": base_rows}, indent=1), encoding="utf-8")
    print(f"Snapshot v{SNAPSHOT_VERSION} {ts}: {len(sm_rows)} token SM "
          f"(>=${min_amount:.0f}) + {len(base_rows)} baseline -> {path.name}")
    return len(sm_rows)


# ────────────────────────────────
# Eval
# ────────────────────────────────

def evaluate_pending(min_age_s: int = 43200) -> None:
    """Ukur forward return SM vs baseline, window sama, median-based."""
    if not STUDY_DIR.exists():
        print("Belum ada snapshot. Jalankan --snapshot dulu.")
        return
    now = time.time()
    sm_ret: list[dict] = []
    base_ret: list[dict] = []
    seen_tokens: set[str] = set()  # dedupe antar-snapshot

    for p in sorted(STUDY_DIR.glob("snapshot_*.json")):
        snap = json.loads(p.read_text(encoding="utf-8"))
        age_h = (now - snap["ts"]) / 3600
        if age_h * 3600 < min_age_s:
            continue
        is_v2 = snap.get("v") == 2
        for b in snap.get("sm", []):
            if b["token"] in seen_tokens:
                continue
            px_now = _price_now(b["token"])
            time.sleep(1)
            if px_now is None or b["snap_price"] <= 0:
                continue
            seen_tokens.add(b["token"])
            sm_ret.append({"symbol": b.get("symbol") or "?",
                           "ret_pct": (px_now - b["snap_price"]) / b["snap_price"] * 100,
                           "amount": b.get("max_amount_usd") or b.get("amount_usd", 0),
                           "n_buys": b.get("n_buys", 1),
                           "lag_min": b.get("lag_min", -1),
                           "age_h": round(age_h, 1), "v": snap.get("v", 1)})
        if is_v2:
            for b in snap.get("baseline", []):
                px_now = _price_now(b["token"])
                time.sleep(1)
                if px_now is None or b["snap_price"] <= 0:
                    continue
                base_ret.append({"ret_pct": (px_now - b["snap_price"]) / b["snap_price"] * 100,
                                 "age_h": round(age_h, 1)})

    if not sm_ret:
        print(f"Belum ada snapshot cukup tua (>= {min_age_s}s).")
        return
    sm = forward_returns(sm_ret)
    base = forward_returns(base_ret)
    print(f"=== SMART MONEY STUDY v2 (n={sm['n']}, window >= {min_age_s//3600}h) ===")
    print(f"SM       : median {sm['median']:+.1f}% | avg {sm['avg']:+.1f}% | "
          f"win {sm['win']}/{sm['n']}")
    if base["n"]:
        print(f"Baseline : median {base['median']:+.1f}% | avg {base['avg']:+.1f}% | "
              f"win {base['win']}/{base['n']}  (n={base['n']}, matched T0+window)")
    print(f"Verdict  : {verdict_delta(sm, base)}")

    # Segmentasi: ukuran trade, lag sinyal, jumlah buy terpisah
    big = [r for r in sm_ret if r["amount"] >= SEGMENT_BIG]
    small = [r for r in sm_ret if r["amount"] < SEGMENT_BIG]
    fresh = [r for r in sm_ret if 0 <= r["lag_min"] <= 30]
    stale_lag = [r for r in sm_ret if r["lag_min"] > 30]
    multi = [r for r in sm_ret if r.get("n_buys", 1) >= 2]
    single = [r for r in sm_ret if r.get("n_buys", 1) == 1]
    for label, seg in ((f"buy >=${SEGMENT_BIG:.0f}", big), (f"buy <${SEGMENT_BIG:.0f}", small),
                       ("lag <=30m (fresh)", fresh), ("lag >30m", stale_lag),
                       ("n_buys >=2 (multiple)", multi), ("n_buys =1", single)):
        st = forward_returns(seg)
        if st["n"]:
            print(f"  segmen {label:<18}: median {st['median']:+.1f}% (n={st['n']}, "
                  f"win {st['win']}/{st['n']})")
    print("  (note: snapshot v1 tanpa baseline — masuk SM side, verdict pakai v2)")

    print("\nTop/bottom:")
    for r in sorted(sm_ret, key=lambda x: -x["ret_pct"])[:8]:
        print(f"  + {r['symbol'][:12]:<14} {r['ret_pct']:+8.1f}%  "
              f"${r['amount']:>6,.0f}  lag={r['lag_min']}m  snap={r['age_h']}h")
    for r in sorted(sm_ret, key=lambda x: x["ret_pct"])[:5]:
        print(f"  - {r['symbol'][:12]:<14} {r['ret_pct']:+8.1f}%  "
              f"${r['amount']:>6,.0f}  lag={r['lag_min']}m  snap={r['age_h']}h")


def main() -> int:
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--snapshot", action="store_true")
    parser.add_argument("--eval", action="store_true")
    parser.add_argument("--min-age", type=int, default=3600)
    parser.add_argument("--min-amount", type=float, default=SNAPSHOT_FLOOR)
    args = parser.parse_args()
    if args.eval:
        evaluate_pending(args.min_age)
    else:
        snapshot_smartmoney(args.min_amount)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
