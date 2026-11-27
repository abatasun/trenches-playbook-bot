# -*- coding: utf-8 -*-
"""[_sol_floor_cf] Counterfactual floor K122 di Solana - kolektor + analisa.

LATAR
  Engine regime di-tune di pool Robinhood. Sejak instance Solana hidup
  (27/11), kandidat yang masuk mcap $40-70rb -> floor K122 $500k menolak
  hampir semua. Pertanyaan: floor itu benar untuk Solana, atau warisan RH?

METODE (offline, nol uang, tanpa menyentuh state live)
  --collect N : ambil snapshot pool (mcap/fdv/liq/harga) + OHLCV 1h (1000 bar)
                dari Gecko, append ke data/sol_floor_cf/pools.jsonl (resumable).
  --analyze   : deteksi setup post-pump-reclaim mekanis di tiap pool, hitung
                mcap pada bar setup (mcap_sekarang * close_bar/harga_sekarang),
                lalu ukur hasil 48 jam ke depan. Bucket per mcap + split waktu.

ATURAN SETUP (mekanis, ditulis sebelum lihat hasil - anti p-hacking)
  * pump   : high maksimum 48 bar terakhir >= 2.0x low minimum 48 bar sebelumnya
  * retrace: setelah peak, close turun >= 25% dari peak
  * reclaim: close menembus 0.80x peak (bar pertama) = bar setup
  * satu setup per pool per 48 bar (dedupe)

UKURAN HASIL (horizon 48 bar = 48 jam)
  * peak_pct : (max high - entry)/entry * 100
  * end_pct  : (close terakhir - entry)/entry * 100
  * dd_pct   : (min low - entry)/entry * 100
  * verdict  : WIN jika peak >= +50% SEBELUM dd <= -30% (urutan bar dihormati),
               DEAD jika dd tercapai lebih dulu, else FLAT

SURVIVORSHIP BIAS (wajib dibaca)
  Gecko hanya punya pool yang masih terindeks. Token yang mati hilang dari
  sampel -> semua angka di sini overstate. Ini uji arah/relatif antar bucket
  mcap, BUKAN estimasi PnL absolut.

Pakai:
  python tools/_sol_floor_cf.py --collect 60
  python tools/_sol_floor_cf.py --analyze
"""
from __future__ import annotations

import argparse
import json
import statistics as stats
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "tools"))

OUT = ROOT / "data" / "sol_floor_cf"
POOLS_JSONL = OUT / "pools.jsonl"
LEGACY_DIR = ROOT / "data" / "pools_legacy_aug"
BASE = "https://api.geckoterminal.com/api/v2"


def _f(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None

SLEEP_S = 12.0         # 5 req/min - IP dipakai bersama engine live + RH + 2 runner
MIN_BARS = 150         # butuh 96 bar baseline + 48 horizon + margin
MIN_AGE_DAYS = 10      # skip pool < 10 hari (belum ada 144 bar)
PUMP_MULT = 2.0
RETRACE_PCT = 25.0
RECLAIM_MULT = 0.80
HORIZON = 48
WIN_PCT = 50.0
DEAD_PCT = -30.0


# ---------------------------------------------------------------- collect
def _discover(n: int) -> list[str]:
    """Kumpulkan pool address dari beberapa endpoint (dedupe, urutan stabil)."""
    from collect import _get_with_backoff
    from trenches.config import TrenchesConfig
    cfg = TrenchesConfig.from_settings(network="solana")
    base = cfg.geckoterminal_base
    urls = [
        f"{base}/networks/solana/pools?page=1",
        f"{base}/networks/solana/pools?page=2",
        f"{base}/networks/solana/pools?page=3",
        f"{base}/networks/solana/pools?page=4",
        f"{base}/networks/solana/pools?page=5",
        f"{base}/networks/solana/trending_pools?page=1",
    ]
    seen, out = set(), []
    for u in urls:
        try:
            payload = _get_with_backoff(u)
        except Exception as e:
            print(f"  discover gagal {u[-40:]}: {type(e).__name__}")
            time.sleep(SLEEP_S)
            continue
        for p in payload.get("data") or []:
            pid = (p.get("id") or "").split("_")[-1]
            if pid and pid not in seen:
                seen.add(pid)
                out.append(pid)
        time.sleep(SLEEP_S)
        if len(out) >= n:
            break
    return out[:n]


def _fetch_one(pool: str) -> dict | None:
    """Snapshot pool + OHLCV 1h. Return dict siap simpan, atau None."""
    from collect import _get_with_backoff
    from trenches.config import TrenchesConfig
    cfg = TrenchesConfig.from_settings(network="solana")
    base = cfg.geckoterminal_base
    try:
        payload = _get_with_backoff(f"{base}/networks/solana/pools/{pool}")
    except Exception as e:
        print(f"  MISS {pool[:12]} snapshot ({type(e).__name__})")
        return None
    d = (payload.get("data") or {})
    a = d.get("attributes") or {}
    price = float(a.get("base_token_price_usd") or 0)
    mcap = float(a.get("market_cap_usd") or a.get("fdv_usd") or 0)
    liq = float(a.get("reserve_in_usd") or 0)
    vol24 = float(a.get("volume_usd", {}).get("h24") or 0)
    bt = ((d.get("relationships") or {}).get("base_token") or {}).get("data") or {}
    tok = (bt.get("id") or "").split("_", 1)[-1]
    created = a.get("pool_created_at") or ""
    if created:
        try:
            import datetime as _dt
            age_d = (time.time() - _dt.datetime.fromisoformat(
                created.replace("Z", "+00:00")).timestamp()) / 86400
            if age_d < MIN_AGE_DAYS:
                print(f"  SKIP {pool[:12]} umur {age_d:.1f}h < {MIN_AGE_DAYS}h")
                return None
        except Exception:
            pass
    time.sleep(SLEEP_S)
    try:
        oh = _get_with_backoff(
            f"{base}/networks/solana/pools/{pool}/ohlcv/hour?aggregate=1&limit=1000")
        bars = oh["data"]["attributes"]["ohlcv_list"]
    except Exception as e:
        print(f"  MISS {pool[:12]} ohlcv ({type(e).__name__})")
        return None
    if not bars or len(bars) < MIN_BARS:
        print(f"  SKIP {pool[:12]} bar={len(bars or [])} (terlalu pendek)")
        return None
    return {"pool": pool, "token": tok, "mcap_now": mcap, "liq_now": liq,
            "price_now": price, "vol24": vol24, "n_bars": len(bars),
            "bars": bars, "fetched_at": int(time.time())}


def cmd_collect(n: int) -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    done = set()
    if POOLS_JSONL.exists():
        for line in POOLS_JSONL.read_text(encoding="utf-8").splitlines():
            try:
                done.add(json.loads(line)["pool"])
            except Exception:
                pass
        print(f"resume: {len(done)} pool sudah ada")
    pools = [p for p in _discover(n * 2) if p not in done][:n]
    print(f"akan ambil {len(pools)} pool (est {len(pools) * 2 * SLEEP_S / 60:.0f} menit)")
    ok = 0
    with POOLS_JSONL.open("a", encoding="utf-8") as fh:
        for i, pool in enumerate(pools, 1):
            rec = _fetch_one(pool)
            if rec:
                fh.write(json.dumps(rec, separators=(",", ":")) + "\n")
                fh.flush()
                ok += 1
                print(f"  [{i}/{len(pools)}] OK {pool[:12]} mcap=${rec['mcap_now']:,.0f} "
                      f"liq=${rec['liq_now']:,.0f} bar={rec['n_bars']}")
            time.sleep(SLEEP_S)
    print(f"selesai: {ok} pool baru tersimpan di {POOLS_JSONL}")
    return 0


# ---------------------------------------------------------------- legacy
def _fetch_legacy(pool, csv_path):
    """Snapshot mcap/liq sekarang + bar dari CSV lama (tanpa call OHLCV)."""
    import csv as _csv
    from collect import _get_with_backoff
    url = f"{BASE}/networks/solana/pools/{pool}"
    try:
        j = _get_with_backoff(url)
    except Exception as e:
        print(f"  MISS snap {pool[:10]}: {e}")
        return None
    time.sleep(SLEEP_S)
    d = (j.get("data") or {})
    a = d.get("attributes") or {}
    mcap = _f(a.get("market_cap_usd")) or _f(a.get("fdv_usd"))
    px = _f(a.get("base_token_price_usd"))
    if not mcap or not px:
        print(f"  SKIP mcap/px kosong {pool[:10]}")
        return None
    bars = []
    with csv_path.open(encoding="utf-8", newline="") as fh:
        for r in _csv.DictReader(fh):
            try:
                bars.append([int(float(r["ts"])), float(r["open"]), float(r["high"]),
                             float(r["low"]), float(r["close"]), float(r["volume_usd"])])
            except Exception:
                continue
    if len(bars) < 60:
        print(f"  SKIP bar {len(bars)} {pool[:10]}")
        return None
    return {"pool": pool, "token": "", "symbol": "", "mcap_now": mcap,
            "liq_now": _f(a.get("reserve_in_usd")) or 0.0, "price_now": px,
            "created": a.get("pool_created_at") or "", "source": "legacy_csv",
            "n_bars": len(bars), "bars": bars}


def cmd_legacy():
    import csv  # noqa: F401  (dipakai di _fetch_legacy)
    done = set()
    if POOLS_JSONL.exists():
        for line in POOLS_JSONL.read_text(encoding="utf-8").splitlines():
            try:
                done.add(json.loads(line)["pool"])
            except Exception:
                pass
    csvs = sorted(LEGACY_DIR.glob("*.csv"))
    todo = [p for p in csvs if p.stem not in done]
    print(f"legacy: {len(csvs)} csv, {len(done)} sudah ada, ambil {len(todo)}")
    ok = 0
    with POOLS_JSONL.open("a", encoding="utf-8") as fh:
        for i, p in enumerate(todo, 1):
            rec = _fetch_legacy(p.stem, p)
            if rec:
                fh.write(json.dumps(rec, separators=(",", ":")) + "\n")
                fh.flush()
                ok += 1
                print(f"  [{i}/{len(todo)}] OK {p.stem[:10]} mcap=${rec['mcap_now']:,.0f} "
                      f"liq=${rec['liq_now']:,.0f} bar={rec['n_bars']}")
            time.sleep(SLEEP_S)
    print(f"selesai legacy: {ok} pool tersimpan")
    return 0


# ---------------------------------------------------------------- analyze
def _find_setups(bars):
    """Deteksi setup post-pump-reclaim pada deret bar (asc by ts).

    bars: [[ts, o, h, l, c, v], ...] naik menurut ts.
    """
    bars = sorted(bars, key=lambda b: b[0])
    out = []
    last_setup_i = -10 ** 9
    n = len(bars)
    for i in range(96, n):
        if i - last_setup_i < HORIZON:
            continue
        win = bars[i - 48:i]           # 48 bar sebelum bar i
        base = bars[i - 96:i - 48]     # 48 bar lebih awal (baseline pump)
        hi = max(b[2] for b in win)
        lo = min(b[3] for b in base)
        if lo <= 0 or hi <= 0:
            continue
        if hi / lo < PUMP_MULT:
            continue
        peak_i = max(range(i - 48, i), key=lambda k: bars[k][2])
        peak = bars[peak_i][2]
        close = bars[i][4]
        if peak <= 0:
            continue
        if (peak - min(b[4] for b in bars[peak_i:i + 1])) / peak * 100 < RETRACE_PCT:
            continue
        if close < peak * RECLAIM_MULT:
            continue
        out.append({"i": i, "ts": bars[i][0], "entry": close, "peak_bar": peak})
        last_setup_i = i
    return out


def _outcome(bars: list, i: int, entry: float) -> dict:
    fwd = bars[i + 1:i + 1 + HORIZON]
    if not fwd or entry <= 0:
        return {}
    peak_pct = dd_pct = 0.0
    verdict = "FLAT"
    for b in fwd:                       # urutan bar dihormati
        hi_pct = (b[2] - entry) / entry * 100
        lo_pct = (b[3] - entry) / entry * 100
        peak_pct = max(peak_pct, hi_pct)
        dd_pct = min(dd_pct, lo_pct)
        # tie-break konservatif: bar yang menyentuh TP dan SL sekaligus dihitung DEAD
        if dd_pct <= DEAD_PCT and verdict == "FLAT":
            verdict = "DEAD"
        elif peak_pct >= WIN_PCT and verdict == "FLAT":
            verdict = "WIN"
    end_pct = (fwd[-1][4] - entry) / entry * 100
    return {"peak_pct": peak_pct, "dd_pct": dd_pct, "end_pct": end_pct,
            "verdict": verdict}


BUCKETS = [(0, 1e5, "<100k"), (1e5, 2.5e5, "100-250k"), (2.5e5, 5e5, "250-500k"),
           (5e5, 1e6, "500k-1M"), (1e6, float("inf"), ">=1M")]


def _bucket(mcap: float) -> str:
    for lo, hi, lbl in BUCKETS:
        if lo <= mcap < hi:
            return lbl
    return "<100k"


def _agg(rows: list[dict]) -> dict:
    n = len(rows)
    if not n:
        return {"n": 0}
    win = sum(1 for r in rows if r["verdict"] == "WIN")
    dead = sum(1 for r in rows if r["verdict"] == "DEAD")
    flat = n - win - dead
    ends = [r["end_pct"] for r in rows]
    peaks = [r["peak_pct"] for r in rows]
    # ekspektasi aturan +50% TP / -30% SL / sisanya exit akhir
    exp = []
    for r in rows:
        if r["verdict"] == "WIN":
            exp.append(WIN_PCT)
        elif r["verdict"] == "DEAD":
            exp.append(DEAD_PCT)
        else:
            exp.append(r["end_pct"])
    return {"n": n, "win": win, "dead": dead, "flat": flat,
            "wr": win / n * 100, "dead_rate": dead / n * 100,
            "med_end": stats.median(ends), "med_peak": stats.median(peaks),
            "exp_mean": stats.mean(exp), "exp_med": stats.median(exp)}


def cmd_analyze() -> int:
    if not POOLS_JSONL.exists():
        print(f"belum ada {POOLS_JSONL} - jalankan --collect dulu")
        return 1
    recs = [json.loads(x) for x in POOLS_JSONL.read_text(encoding="utf-8").splitlines() if x.strip()]
    setups = []
    for r in recs:
        pn, pr = r.get("price_now") or 0, r.get("mcap_now") or 0
        if pn <= 0 or pr <= 0:
            continue
        bars = r["bars"]
        first_ts = min(b[0] for b in bars)
        for s in _find_setups(bars):
            mcap_t = pr * (s["entry"] / pn)          # mcap di bar setup
            o = _outcome(bars, s["i"], s["entry"])
            if not o:
                continue
            setups.append({"pool": r["pool"], "token": r.get("token"),
                           "first_ts": first_ts, "setup_ts": s["ts"],
                           "mcap": mcap_t, "bucket": _bucket(mcap_t),
                           "liq_now": r.get("liq_now") or 0, **o})
    print(f"\npool tersimpan : {len(recs)}")
    print(f"setup terdeteksi: {len(setups)}")
    if not setups:
        return 0
    print(f"rentang setup  : {time.strftime('%d/%m/%y', time.localtime(min(s['setup_ts'] for s in setups)))}"
          f" - {time.strftime('%d/%m/%y', time.localtime(max(s['setup_ts'] for s in setups)))}")

    print("\n=== BUCKET MCAP (semua waktu) ===")
    print(f"{'bucket':>12} {'n':>4} {'WR%':>6} {'DEAD%':>6} {'medPeak':>8} {'medEnd':>8} {'expAvg':>8}")
    for lo, hi, lbl in BUCKETS:
        a = _agg([s for s in setups if s["bucket"] == lbl])
        if not a["n"]:
            print(f"{lbl:>12} {0:>4}")
            continue
        print(f"{lbl:>12} {a['n']:>4} {a['wr']:>6.1f} {a['dead_rate']:>6.1f} "
              f"{a['med_peak']:>+8.1f} {a['med_end']:>+8.1f} {a['exp_mean']:>+8.1f}")

    # split waktu: 60% awal setup = train, 40% akhir = test
    setups.sort(key=lambda s: s["setup_ts"])
    cut = int(len(setups) * 0.6)
    tr, te = setups[:cut], setups[cut:]
    print(f"\n=== SPLIT WAKTU (cutoff {time.strftime('%d/%m/%y', time.localtime(te[0]['setup_ts']))}) ===")
    for nm, part in (("train 60%", tr), ("test 40%", te)):
        a = _agg(part)
        print(f"{nm}: n={a['n']:>3} WR={a['wr']:>5.1f}% DEAD={a['dead_rate']:>5.1f}% "
              f"medEnd={a['med_end']:>+7.1f}% expAvg={a['exp_mean']:>+7.1f}")

    print("\n=== UJI PERTANYAAN: floor 500k vs band bawah ===")
    for nm, pred in (("mcap >= 500k (floor live)", lambda s: s["mcap"] >= 5e5),
                     ("mcap 100-500k (ditolak floor)", lambda s: 1e5 <= s["mcap"] < 5e5),
                     ("mcap < 100k (ditolak)", lambda s: s["mcap"] < 1e5)):
        for part_nm, part in (("train", tr), ("test", te)):
            a = _agg([s for s in part if pred(s)])
            if a["n"]:
                print(f"  {nm:<30} {part_nm:<5} n={a['n']:>3} WR={a['wr']:>5.1f}% "
                      f"expAvg={a['exp_mean']:>+7.1f}% dead={a['dead_rate']:>5.1f}%")
            else:
                print(f"  {nm:<30} {part_nm:<5} n=0")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--collect", type=int, default=0, metavar="N")
    ap.add_argument("--analyze", action="store_true")
    ap.add_argument("--legacy", action="store_true")
    a = ap.parse_args()
    if a.legacy:
        return cmd_legacy()
    if a.collect:
        return cmd_collect(a.collect)
    if a.analyze:
        return cmd_analyze()
    print(__doc__)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
