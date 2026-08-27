"""Scan Base chain — kumpulkan trending pool + cek kandidat reclaim."""
import csv
import json
import statistics
import time
import urllib.request
from pathlib import Path

BASE = "https://api.geckoterminal.com/api/v2/networks/base"
OUT = Path(__file__).resolve().parent.parent / "data" / "base_pools"


def http_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"})
    with urllib.request.urlopen(req, timeout=25) as r:
        return json.loads(r.read().decode())


def get(url, tries=5):
    for i in range(tries):
        try:
            d = http_json(url)
            if d and d.get("data") is not None:
                return d
        except Exception as e:
            if "429" in str(getattr(e, "code", "")):
                time.sleep(15 + i * 8)
                continue
        time.sleep(6)
    raise RuntimeError(f"gagal fetch {url[:60]}")


def main():
    print("Fetch trending pools base...")
    payload = get(f"{BASE}/trending_pools?page=1")
    pools = [p["id"].split("_")[-1] for p in payload["data"][:20]]
    print(f"{len(pools)} pool ditemukan\n")

    OUT.mkdir(parents=True, exist_ok=True)
    eligible = 0
    for pool in pools:
        try:
            time.sleep(6)
            snap = get(f"{BASE}/pools/{pool}")
            a = snap["data"]["attributes"]
            liq = float(a.get("reserve_in_usd") or 0)
            name = (a.get("name") or "")[:24]
            time.sleep(6)
            oc = get(f"{BASE}/pools/{pool}/ohlcv/hour?aggregate=1&limit=1000")
            ohlcv = oc["data"]["attributes"]["ohlcv_list"]
            closes = [r[4] for r in ohlcv]
            vols = [r[5] for r in ohlcv]
            start = closes[0] if closes else 0
            peak = max(closes) if closes else 0
            pump = (peak - start) / start * 100 if start > 0 else 0
            med_vol = statistics.median(vols) if vols else 0

            with open(OUT / f"{pool}.csv", "w", newline="", encoding="utf-8") as f:
                w = csv.writer(f)
                w.writerow(["ts", "open", "high", "low", "close", "volume_usd"])
                for r in sorted(ohlcv, key=lambda x: x[0]):
                    w.writerow(r)

            ok = pump >= 100 and med_vol >= 2000
            if ok:
                eligible += 1
            tag = "ELIGIBLE" if ok else "skip"
            print(f"  [{tag}] {pool[:14]} {name:<24} pump={pump:>6.0f}% "
                  f"vol=${med_vol:>8,.0f} liq=${liq:,.0f} bars={len(ohlcv)}")
        except Exception as e:
            print(f"  [ERR] {pool[:14]} {str(e)[:55]}")

    print(f"\nSelesai: {eligible} eligible dari {len(pools)} | cache di {OUT}")


if __name__ == "__main__":
    main()
