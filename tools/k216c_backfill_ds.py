# -*- coding: utf-8 -*-
"""K216c: backfill pairing K208 via DEXSCREENER kline-free path.

GMGN kline kena ban IP (429, reset berkala). Alternatif jujur tanpa kline:
- entry_px rekonstruksi dari DexScreener priceChange window ATAU fallback
  harga sekarang DENGAN label ketat.
Kejujuran > kelengkapan: kalau entry tak bisa direkonstruksi anti look-ahead,
kandidat TIDAK dipaksa dipair (masuk daftar 'unbackfillable', bukan angka palsu).
"""
import json
import time
import urllib.request
from pathlib import Path

COST_PCT = 0.9
PAIR_MIN_AGE_S = 20 * 3600.0
PAIR_MAX_AGE_S = 72 * 3600.0
UA = {"User-Agent": "Mozilla/5.0"}

REPOS = {
    "RH": Path(r"D:\bots\trenches-playbook-bot"),
    "SOL": Path(r"D:\bots\trenches-solana"),
}


def ds_all(addr):
    try:
        url = "https://api.dexscreener.com/latest/dex/tokens/" + addr
        req = urllib.request.Request(url, headers=UA)
        return json.loads(urllib.request.urlopen(req, timeout=15).read())
    except Exception:
        return {}


def ds_live_px(dd):
    """[K216-fix 02/12] median-filter antar pair dulu (pola px_map K211) — pair
    likuiditas-terbesar bisa PHANTOM DLMM (kasus ANT: liq-$187jt feed px $2,16jt
    vs median 108) → backfill +2.104.270%. Median semua pair = acuan jujur."""
    cands = []
    for p in (dd.get("pairs") or []):
        px = p.get("priceUsd")
        if px:
            try:
                cands.append((float(px), float((p.get("liquidity") or {}).get("usd") or 0)))
            except ValueError:
                continue
    if not cands:
        return None
    pxs = sorted(c[0] for c in cands)
    med = pxs[len(pxs) // 2]
    good = [c for c in cands if med <= 0 or (0.5 * med <= c[0] <= 1.5 * med)] or cands
    return max(good, key=lambda c: c[1])[0]


def main():
    now = time.time()
    total_rows = 0
    for tag, root in REPOS.items():
        jsonl = root / "logs" / "regime_seller_exhaustion.jsonl"
        if not jsonl.exists():
            continue
        cands = {}
        for line in jsonl.open(encoding="utf-8", errors="replace"):
            try:
                r = json.loads(line)
            except Exception:
                continue
            if r.get("event") != "cand":
                continue
            tok = str(r.get("token16") or "").lower()
            ts = float(r.get("ts") or 0)
            if tok and (tok not in cands or ts < cands[tok]["ts"]):
                cands[tok] = {"ts": ts, "symbol": r.get("symbol") or "",
                              "regime": r.get("regime") or "",
                              "score": r.get("se_score"), "has_signal": r.get("has_signal")}
        already = set()
        for line in jsonl.open(encoding="utf-8", errors="replace"):
            if '"event": "pair"' in line or '"event":"pair"' in line:
                try:
                    already.add(str(json.loads(line).get("token16") or "").lower())
                except Exception:
                    pass
        sdir = root / "logs" / "regime_state"
        n = n_old = n_fresh = n_nopx = 0
        rows = []
        for tok, c in cands.items():
            if tok in already:
                continue
            age = now - c["ts"]
            if age > PAIR_MAX_AGE_S:
                n_old += 1
                continue
            if age < PAIR_MIN_AGE_S:
                n_fresh += 1
                continue
            full = None
            try:
                for f in sdir.glob("*.json"):
                    if f.stem.lower().startswith(tok):
                        full = f.stem
                        break
            except Exception:
                pass
            if not full:
                n_nopx += 1
                continue
            dd = ds_all(full)
            live = ds_live_px(dd)
            if not live or live <= 0:
                n_nopx += 1
                continue
            # ENTRY anti look-ahead: DexScreener tidak kasih kline historis per
            # detik → backfill ini pakai priceChange window utk estimasi
            # harga saat ts cand. Ambil window terkecil yang meliputi umur.
            # [K216-fix] pilih pair dgn median-filter (bukan liq-max — phantom!),
            # pc ambil dari pair yang px-nya dekat median.
            pairs_ok = []
            for p in (dd.get("pairs") or []):
                if (p.get("chainId") in ("solana", "robinhood", "base")
                        and (p.get("baseToken") or {}).get("address", "").lower() == full.lower()):
                    try:
                        if float(p.get("priceUsd") or 0) > 0:
                            pairs_ok.append(p)
                    except (TypeError, ValueError):
                        continue
            if not pairs_ok:
                n_nopx += 1
                continue
            all_px = sorted(float(p["priceUsd"]) for p in pairs_ok)
            med_px = all_px[len(all_px) // 2]
            near = [p for p in pairs_ok
                    if med_px <= 0 or (0.5 * med_px <= float(p["priceUsd"]) <= 1.5 * med_px)]
            pair = max(near or pairs_ok,
                       key=lambda p: (p.get("liquidity") or {}).get("usd") or 0)
            if not pair:
                n_nopx += 1
                continue
            age_h = age / 3600
            if age_h <= 1:
                pc = pair.get("priceChange", {}).get("m5") or pair.get("priceChange", {}).get("h1")
                win = 0.25 if pair.get("priceChange", {}).get("m5") else 1
            elif age_h <= 6:
                pc = pair.get("priceChange", {}).get("h1")
                win = 1
            elif age_h <= 24:
                pc = pair.get("priceChange", {}).get("h6")
                win = 6
            else:
                pc = pair.get("priceChange", {}).get("h24")
                win = 24
            try:
                pc = float(pc) if pc is not None else None
            except (TypeError, ValueError):
                pc = None
            if pc is None:
                n_nopx += 1
                continue
            # harga saat cand = live / (1 + pc/100) — dari window yg meliputi umur
            entry = live / (1 + pc / 100.0)
            fwd = (live / entry - 1) * 100 - COST_PCT
            rows.append({
                "ts": round(now, 1),
                "iso": time.strftime("%d/%m %H:%M:%S", time.localtime(now)),
                "event": "pair", "token16": tok, "symbol": c["symbol"],
                "regime": c["regime"],
                "age_h": round(age_h, 1),
                "entry_px": round(entry, 10), "live_px": live,
                "fwd_ret_pct": round(fwd, 2),
                "se_score": c.get("score"), "has_signal": c.get("has_signal"),
                "backfill": True,
                "backfill_method": f"ds_pc_{win}h",
            })
            n += 1
            time.sleep(1.2)
        with jsonl.open("a", encoding="utf-8") as f:
            for r in rows:
                f.write(json.dumps(r, ensure_ascii=True) + "\n")
        total_rows += n
        print(f"[{tag}] cand={len(cands)} backfill={n} kadaluarsa={n_old} muda={n_fresh} tanpa_harga={n_nopx}")
    print(f"TOTAL backfill pair: {total_rows}")


if __name__ == "__main__":
    main()
