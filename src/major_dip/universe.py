"""Major Dip universe discovery — pool MAJOR RH via dexscreener.

Gate: mcap > $50M & liq > $500K (di pool terbesar token).
"""
from __future__ import annotations

import json
import urllib.request

DEX_TOKENS = "https://api.dexscreener.com/latest/dex/tokens/{addr}"


def _get_json(url: str, timeout: int = 15):
    req = urllib.request.Request(url, headers={"Accept": "application/json",
                                               "User-Agent": "Mozilla/5.0"})
    return json.loads(urllib.request.urlopen(req, timeout=timeout).read())


def discover_major_pools(cfg) -> list[dict]:
    """Return list kandidat MAJOR: {token, symbol, pair, mcap, liq, vol24}.

    Sumber: daftar statis token RH besar (hardcoded watch — dexscreener tidak punya
    endpoint 'top by mcap per chain' keyless yang stabil) + dexscreener validation.
    """
    # Seeds statis (dikenal besar) + discovery dinamis dari GeckoTerminal trending RH.
    # Sebuah token menjadi kandidat kalau mcap pool terbesarnya >= gate MAJOR.
    seeds = [
        ("0x39dbed3a2bd333467115de45665cc57f813c4571", "PONS"),
        ("0x020bfc650a365f8bb26819deaabf3e21291018b4", "CASHCAT"),
        ("0xca9c78dd337a67f6e0077f65f5e9218719d30edf", "NET"),
    ]
    # Discovery dinamis: trending pools RH (24h) via Gecko — ambil base token unik
    try:
        req = urllib.request.Request(
            f"{cfg.geckoterminal_base}/networks/{cfg.network}/pools"
            f"?sort=h24_volume_usd_liquidity_desc&limit=20",
            headers={"Accept": "application/json", "User-Agent": "Mozilla/5.0"})
        pools = json.loads(urllib.request.urlopen(req, timeout=15).read()).get("data", [])
        for pl in pools:
            rel = (pl.get("relationships", {}).get("base_token", {})
                   .get("data", {}).get("id") or "")
            if "_" in rel:
                addr = rel.split("_", 1)[1]
                a = pl.get("attributes", {})
                liq = float(a.get("reserve_in_usd") or 0)
                if liq >= cfg.min_liquidity_usd:
                    seeds.append((addr, a.get("name", "?").split(" / ")[0]))
    except Exception:
        pass  # discovery gagal = pakai seeds statis saja
    seen: set[str] = set()
    out = []
    for addr, label in seeds:
        if addr in seen:
            continue
        seen.add(addr)
        try:
            j = _get_json(DEX_TOKENS.format(addr=addr))
        except Exception:
            continue
        pairs = [p for p in (j.get("pairs") or []) if p.get("chainId") == cfg.network]
        if not pairs:
            continue
        pairs.sort(key=lambda p: -float((p.get("liquidity") or {}).get("usd") or 0))
        p = pairs[0]
        mcap = float(p.get("marketCap") or 0)
        liq = float((p.get("liquidity") or {}).get("usd") or 0)
        if mcap < cfg.min_mcap_usd or liq < cfg.min_liquidity_usd:
            continue
        out.append({
            "token": addr,
            "symbol": p.get("baseToken", {}).get("symbol") or label,
            "pair": p.get("pairAddress"),
            "mcap": mcap, "liq": liq,
            "vol24": float((p.get("volume") or {}).get("h24") or 0),
        })
    return out
