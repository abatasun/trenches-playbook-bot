# -*- coding: utf-8 -*-
"""K216b: BACKFILL pairing K208 kandidat lama (read-only ke kandidat, append jsonl).

Kandidat lama tidak selamat dari restart (bug in-memory, fix K216 baru dipasang).
Rekonstruksi jujur anti look-ahead:
- entry_px = harga di kline 5m TEPAT pada ts cand (candle open/close ts itu)
- live_px  = harga live sekarang (DEX/GMGN)
- fwd_ret  = (live/entry - 1)*100 - COST_PCT, NET cost sama dgn pair live
- window sama: 20-72j; lama diberi label backfill=True (kohort terpisah saat
  analisa; digabung hanya kalau konsisten).
Output: append ke regime_seller_exhaustion.jsonl repo masing-masing.
"""
import json
import subprocess
import time
import urllib.request
from pathlib import Path

COST_PCT = 0.9
PAIR_MIN_AGE_S = 20 * 3600.0
PAIR_MAX_AGE_S = 72 * 3600.0

REPOS = {
    "RH": {"root": Path(r"D:\bots\trenches-playbook-bot"), "chain": "robinhood"},
    "SOL": {"root": Path(r"D:\bots\trenches-solana"), "chain": "sol"},
}
UA = {"User-Agent": "Mozilla/5.0"}


def gmgn_kline_1m_close(chain, addr, ts_epoch):
    """Close candle 1m yang memuat ts (anti look-ahead: harga di detik itu)."""
    t0 = int(ts_epoch) - 60
    t1 = int(ts_epoch) + 60
    cmd = ["cmd", "/c", "gmgn-cli", "market", "kline", "--chain", chain,
           "--address", addr, "--resolution", "1m",
           "--from", str(t0), "--to", str(t1), "--raw"]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=90)
        kl = json.loads(r.stdout).get("list") or []
    except Exception:
        return None
    if not kl:
        return None
    best = min(kl, key=lambda k: abs(int(k["time"]) // 1000 - ts_epoch))
    try:
        return float(best["close"])
    except (KeyError, ValueError):
        return None


def dexscreener_live(addr):
    try:
        url = "https://api.dexscreener.com/latest/dex/tokens/" + addr
        req = urllib.request.Request(url, headers=UA)
        d = json.loads(urllib.request.urlopen(req, timeout=15).read())
        cands = []
        for p in (d.get("pairs") or []):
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
    except Exception:
        return None


def full_addr(tok16, chain):
    """cand jsonl hanya simpan token16 — resolve alamat penuh dari state engine."""
    if len(tok16) > 20:
        return tok16
    sdir = REPOS[chain.upper() if chain != "sol" else "SOL"]["root"] / "logs" / "regime_state"
    try:
        for f in sdir.glob("*.json"):
            if f.stem.lower().startswith(tok16.lower()):
                return f.stem
    except Exception:
        pass
    return None


def main():
    now = time.time()
    for tag, cfg in REPOS.items():
        jsonl = cfg["root"] / "logs" / "regime_seller_exhaustion.jsonl"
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
            # ts kandidat TERAWAL (sebelum fix K209c ts bisa ter-refresh — ambil min)
            if tok not in cands or (r.get("ts") or now) < cands[tok]["ts"]:
                cands[tok] = {"ts": float(r.get("ts") or 0),
                              "symbol": r.get("symbol") or "",
                              "regime": r.get("regime") or "",
                              "score": r.get("se_score"),
                              "has_signal": r.get("has_signal")}
        already = set()
        for line in jsonl.open(encoding="utf-8", errors="replace"):
            if '"event": "pair"' in line or '"event":"pair"' in line:
                try:
                    already.add(str(json.loads(line).get("token16") or "").lower())
                except Exception:
                    pass
        n_pair = n_skip_old = n_skip_fresh = n_nopx = 0
        rows = []
        for tok, c in cands.items():
            if tok in already:
                continue
            age = now - c["ts"]
            if age > PAIR_MAX_AGE_S:
                n_skip_old += 1
                continue
            if age < PAIR_MIN_AGE_S:
                n_skip_fresh += 1
                continue
            chain = cfg["chain"]
            full = tok if len(tok) > 20 else None
            # resolve alamat penuh via state dir repo ini
            sdir = cfg["root"] / "logs" / "regime_state"
            if not full:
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
            entry = gmgn_kline_1m_close(chain, full, c["ts"])
            if not entry or entry <= 0:
                n_nopx += 1
                continue
            live = dexscreener_live(full)
            if not live or live <= 0:
                n_nopx += 1
                continue
            fwd = (live / entry - 1) * 100 - COST_PCT
            rows.append({
                "ts": round(now, 1),
                "iso": time.strftime("%d/%m %H:%M:%S", time.localtime(now)),
                "event": "pair", "token16": tok, "symbol": c["symbol"],
                "regime": c["regime"],
                "age_h": round(age / 3600, 1),
                "entry_px": entry, "live_px": live,
                "fwd_ret_pct": round(fwd, 2),
                "se_score": c.get("score"), "has_signal": c.get("has_signal"),
                "backfill": True,
            })
            time.sleep(1.5)
        with jsonl.open("a", encoding="utf-8") as f:
            for r in rows:
                f.write(json.dumps(r, ensure_ascii=True) + "\n")
        print(f"[{tag}] cand_total={len(cands)} | backfill_pair={len(rows)} | "
              f"skip_kadaluarsa={n_skip_old} skip_terlalu_muda={n_skip_fresh} tanpa_harga={n_nopx}")


if __name__ == "__main__":
    main()
