"""Smart Money Predictive-Value Study.

Uji apakah "smart money beli token X" punya nilai prediktif (token
berkinerja lebih baik ke depan daripada baseline).

Karena tidak ada data historis smart money, pakai forward-return:
  1. Snapshot: smart money buys + harga token SAAT ITU (Birdeye)
  2. Setelah N jam: ukur return = (harga_sekarang - harga_snapshot) / harga_snapshot
  3. Baseline: return rata-rata SEMUA pool yang kita track (data/pools/)
  4. Bandingkan: apakah return token smart-money > baseline?

Disimpan ke data/smartmoney_study/ — koleksi berjalan, evaluasi kapan saja.

Contoh:
  python tools/smartmoney_study.py --snapshot    # ambil snapshot sekarang
  python tools/smartmoney_study.py --eval --min-age 7200   # ukur setelah 2 jam
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

STUDY_DIR = ROOT / "data" / "smartmoney_study"
POOLS_DIR = ROOT / "data" / "pools"


def _price_now(token_addr: str) -> float | None:
    from dotenv import load_dotenv
    load_dotenv(ROOT / ".env")
    from trenches.config import TrenchesConfig
    from trenches.data import birdeye_token_overview, DataSourceError, RateLimitError
    try:
        ov = birdeye_token_overview(TrenchesConfig(), token_addr)
        return ov.price_usd
    except (DataSourceError, RateLimitError):
        return None


def snapshot_smartmoney() -> int:
    """Ambil smart money buys + harga saat ini -> simpan snapshot."""
    from trenches.gmgn import gmgn_smartmoney_feed

    STUDY_DIR.mkdir(parents=True, exist_ok=True)
    trades = gmgn_smartmoney_feed(chain="sol")
    buys = [t for t in trades if t.side == "buy" and t.amount_usd > 0]
    ts = int(time.time())
    rows = []
    for t in buys[:40]:  # batas 40 token per snapshot (rate limit Birdeye)
        px = _price_now(t.token_address)
        time.sleep(1)
        if px is None or px <= 0:
            continue
        rows.append({"token": t.token_address, "symbol": t.token_symbol,
                     "amount_usd": t.amount_usd, "maker": t.maker,
                     "trade_ts": t.timestamp, "snap_price": px})
    path = STUDY_DIR / f"snapshot_{ts}.json"
    path.write_text(json.dumps({"ts": ts, "buys": rows}, indent=2), encoding="utf-8")
    print(f"Snapshot {ts}: {len(rows)} token smart-money (harga tercatat) -> {path.name}")
    return len(rows)


def _pool_last_price(csv_path: Path) -> float | None:
    """Harga terakhir dari CSV pool (baseline)."""
    try:
        lines = csv_path.read_text(encoding="utf-8").strip().splitlines()
        # header?
        if lines and not lines[0][0].isdigit():
            lines = lines[1:]
        if not lines:
            return None
        last = lines[-1].split(",")
        return float(last[1])  # close
    except Exception:
        return None


def baseline_return(min_age_s: int) -> dict:
    """Baseline: return pool tracked sejak min_age_s lalu.

    Approx: pakai harga candle terakhir vs harga candle ~min_age_s sebelumnya
    (anggap 1 candle 5m utk estimasi jumlah bar). Ini proxy kasar.
    """
    import csv as _csv
    rows = []
    for p in sorted(POOLS_DIR.glob("*.csv"))[:40]:
        try:
            lines = p.read_text(encoding="utf-8").strip().splitlines()
            if lines and not lines[0][0].isdigit():
                lines = lines[1:]
            if len(lines) < 5:
                continue
            last = float(lines[-1].split(",")[1])
            prev = float(lines[0].split(",")[1])
            ret = (last - prev) / prev if prev else 0
            rows.append(ret)
        except Exception:
            continue
    if not rows:
        return {"n": 0, "avg_ret": 0}
    return {"n": len(rows), "avg_ret": sum(rows) / len(rows)}


def evaluate_pending(min_age_s: int = 3600) -> None:
    """Ukur forward return smart-money token vs baseline."""
    if not STUDY_DIR.exists():
        print("Belum ada snapshot. Jalankan --snapshot dulu.")
        return
    rows = []
    for p in sorted(STUDY_DIR.glob("snapshot_*.json")):
        snap = json.loads(p.read_text(encoding="utf-8"))
        age = time.time() - snap["ts"]
        if age < min_age_s:
            continue
        for b in snap["buys"]:
            now = _price_now(b["token"])
            time.sleep(1)
            if now is None or b["snap_price"] <= 0:
                continue
            ret = (now - b["snap_price"]) / b["snap_price"] * 100
            rows.append({"symbol": b["symbol"], "ret_pct": ret,
                         "amount": b["amount_usd"], "age_h": round(age / 3600, 1)})
    if not rows:
        print(f"Belum ada snapshot cukup tua (>= {min_age_s}s).")
        return

    avg_ret = sum(r["ret_pct"] for r in rows) / len(rows)
    wins = sum(1 for r in rows if r["ret_pct"] > 0)
    base = baseline_return(min_age_s)
    print(f"=== SMART MONEY PREDICTIVE STUDY (n={len(rows)}) ===")
    print(f"Umur snapshot >= {min_age_s}s")
    print(f"Avg return token smart-money: {avg_ret:+.2f}% | win rate: {wins}/{len(rows)} ({wins/len(rows)*100:.0f}%)")
    if base["n"]:
        print(f"Baseline (semua pool):          {base['avg_ret']*100:+.2f}% (n={base['n']})")
        delta = avg_ret - base["avg_ret"] * 100
        verdict = "✅ EDGE POSITIF" if delta > 0 and avg_ret > 0 else ("❌ TIDAK ADA EDGE" if delta <= 0 else "⚠️ mixed")
        print(f"Delta vs baseline: {delta:+.2f}% -> {verdict}")
    print()
    for r in sorted(rows, key=lambda x: -x["ret_pct"])[:15]:
        print(f"  {r['symbol'][:12]:<14} {r['ret_pct']:+7.2f}%  ${r['amount']:>7,.0f}  age={r['age_h']}h")


def main() -> int:
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--snapshot", action="store_true")
    parser.add_argument("--eval", action="store_true")
    parser.add_argument("--min-age", type=int, default=3600)
    args = parser.parse_args()
    if args.eval:
        evaluate_pending(args.min_age)
    else:
        snapshot_smartmoney()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
