#!/usr/bin/env python3
"""
LP Launchpad Scanner — Robinhood Chain (4663)
Meniru pola wallet 0x51ffe129...5EdB (Fase 2 "Fee Harvester Launchpad"):
  pool meme x USDG Uniswap V4 launchpad, fee tinggi, volume frenzy, entry netral.

Sumber data:
  - Krystal top_pools (chainId=4663, full list, filter lokal)
  - DexScreener enrich pairCreatedAt (umur pool) untuk top kandidat (hemat call)

Output: tabel ranking + snapshot JSON + blok LINKS.

Pakai (on-demand, tanpa cron, tanpa sentuh bot):
  python scripts/lp_launchpad_scanner.py                 # top 20
  python scripts/lp_launchpad_scanner.py --limit 30
  python scripts/lp_launchpad_scanner.py --min-feeyield 0.05 --max-age-h 48
  python scripts/lp_launchpad_scanner.py --json out.json
"""
import sys, json, time, argparse, urllib.request

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

CHAIN = "4663"
USDG = "0x5fc5360d0400a0fd4f2af552add042d716f1d168"
KRYSTAL = f"https://api.krystal.app/all/v2/lp_explorer/top_pools?chainId={CHAIN}&sortBy=apr&orderBy=desc"
DEXSCREENER = "https://api.dexscreener.com/latest/dex/tokens/{}"


def fnum(x, default=0.0):
    try:
        return float(x)
    except (TypeError, ValueError):
        return default


def get_json(url, timeout=25):
    req = urllib.request.Request(url, headers={
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
        "Accept": "application/json",
    })
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read())


def fetch_pools():
    d = get_json(KRYSTAL)
    pools = d.get("result") or []
    # verifikasi filter chain benar-benar dihormati
    bad = [p for p in pools if str(p.get("chainId")) != CHAIN]
    return pools, len(bad)


def enrich_age(pools, max_n=20):
    """DexScreener pairCreatedAt untuk pool teratas saja (hemat request)."""
    out = {}
    for p in pools[:max_n]:
        ca = None
        for t in (p.get("token0"), p.get("token1")):
            a = (t or {}).get("address", "")
            if a and a.lower() not in (USDG, "0xeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeee"):
                ca = a
        if not ca:
            continue
        try:
            dd = get_json(DEXScreener_url(ca))
            pairs = dd.get("pairs") or []
            for pr in pairs:
                if str(pr.get("chainId")).lower() == "robinhood" and \
                   (pr.get("pairAddress") or "").lower() == (p.get("poolAddress") or "").lower():
                    out[p["poolAddress"].lower()] = pr.get("pairCreatedAt")
                    break
        except Exception:
            pass
        time.sleep(0.3)
    return out


def DEXScreener_url(ca):
    return DEXScreener.format(ca)


def score_pool(p):
    tvl = fnum(p.get("tvlUsd"))
    s24 = p.get("stat24h") or {}
    s1h = p.get("stat1h") or {}
    s7d = p.get("stat7d") or {}
    vol24 = fnum(s24.get("volumeUsd"))
    fee24 = fnum(s24.get("feeUsd"))
    vol1h = fnum(s1h.get("volumeUsd"))
    apr7d = fnum(s7d.get("apr"))
    dd24 = fnum(p.get("drawdown24h"))
    fee_yield = fee24 / tvl if tvl > 0 else 0          # proxy yield harian (fee24/tvl)
    vel = vol24 / tvl if tvl > 0 else 0                # velocity = berapa x TVL berputar/hari
    momentum = (vol1h * 24) / vol24 if vol24 > 0 else 0  # >1 = akselerasi, <1 = melambat
    return {
        "fee_yield": fee_yield, "velocity": vel, "momentum": momentum,
        "apr7d": apr7d, "dd24": dd24, "tvl": tvl, "vol24": vol24, "fee24": fee24,
    }


def fmt_usd(x):
    x = fnum(x)
    if abs(x) >= 1_000_000:
        return f"${x/1e6:.2f}M"
    if abs(x) >= 1_000:
        return f"${x/1e3:.1f}k"
    return f"${x:.0f}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=20)
    ap.add_argument("--min-feeyield", type=float, default=0.02, help="fee24h/TVL min (0.02=2%/hari)")
    ap.add_argument("--min-tvl", type=float, default=2000)
    ap.add_argument("--max-age-h", type=float, default=0, help="0=skip filter umur")
    ap.add_argument("--min-velocity", type=float, default=1.0)
    ap.add_argument("--json", type=str, default="")
    args = ap.parse_args()

    pools, bad_chain = fetch_pools()
    print(f"fetched {len(pools)} pool (chainId!=4663: {bad_chain})")

    cands = []
    for p in pools:
        # hanya V4 dengan USDG sebagai salah satu sisi
        t0 = (p.get("token0") or {}).get("address", "").lower()
        t1 = (p.get("token1") or {}).get("address", "").lower()
        if USDG not in (t0, t1):
            continue
        proto = (p.get("protocol") or "").lower()
        if "v4" not in proto and "uniswapv4" not in proto:
            continue
        sc = score_pool(p)
        if sc["fee_yield"] < args.min_feeyield:
            continue
        if sc["tvl"] < args.min_tvl:
            continue
        if sc["velocity"] < args.min_velocity:
            continue
        hooks = p.get("hooks") or "0x0"
        is_hooked = hooks not in ("0x0", "0x0000000000000000000000000000000000000000", None, "")
        meme = (p.get("token0") or {}).get("symbol") if t0 != USDG else (p.get("token1") or {}).get("symbol")
        meme_ca = t0 if t0 != USDG else t1
        cands.append({
            "pair": p.get("pairName") or f"{meme}/USDG",
            "meme": meme, "memeCa": meme_ca,
            "poolId": p.get("poolAddress"),
            "lpFee": fnum(p.get("lpFee")), "dynamicFee": bool(p.get("dynamicFee")),
            "hooked": is_hooked, "hooks": hooks if is_hooked else "",
            **sc,
        })

    # ranking: fee_yield turun, momentum sebagai tiebreak
    cands.sort(key=lambda c: (-c["fee_yield"], -c["momentum"]))
    top = cands[: args.limit]

    ages = enrich_age(top)
    now_ms = time.time() * 1000
    for c in top:
        ts = ages.get((c["poolId"] or "").lower())
        c["ageH"] = round((now_ms - ts) / 3.6e6, 1) if ts else None

    if args.max_age_h > 0:
        top = [c for c in top if c["ageH"] is not None and c["ageH"] <= args.max_age_h]

    print(f"\n{kandidat_header()}")
    for i, c in enumerate(top, 1):
        age = f"{c['ageH']:.0f}j" if c["ageH"] is not None else "  ? "
        hook = "HOOK" if c["hooked"] else "free"
        dyn = "dyn" if c["dynamicFee"] else f"{c['lpFee']:.1f}%"
        print(f"{i:>2} {c['pair'][:16]:16} {dyn:>6} {fmt_usd(c['tvl']):>8} {fmt_usd(c['vol24']):>8} "
              f"{fmt_usd(c['fee24']):>8} {c['fee_yield']*100:>6.1f}% {c['velocity']:>5.1f}x "
              f"{c['momentum']:>5.2f} {c['apr7d']:>8.0f}% {c['dd24']:>6.0f}% {age:>5} {hook:>5}")

    print("\n== LINKS ==")
    for c in top:
        pid = c["poolId"]
        print(f"{c['pair'][:16]:16} https://dexscreener.com/robinhood/{pid}")
        print(f"{'':16} https://app.uniswap.org/explore/pools/robinhood/{pid}")

    if args.json:
        json.dump(top, open(args.json, "w"), indent=1)
        print(f"\nsnapshot: {args.json}")

    print(
        "\nCATATAN STRATEGI (mimik 0x51ffe Fase 2):\n"
        "- pilih pool fee_yield tinggi + momentum >=1 (akselerasi volume)\n"
        "- entry netral di harga kini, range lebar (+2x/-50%)\n"
        "- sizing seragam, 15-25 pool paralel, max 5% modal/token\n"
        "- exit: fee terkumpul & aging >24 jam -> rotasi\n"
        "- pool HOOK: uji mint kecil dulu (eth_call simulate) - bisa permissioned"
    )


def kandidat_header():
    return (f"{'#':>2} {'PAIR':16} {'FEE':>6} {'TVL':>8} {'VOL24h':>8} {'FEE24h':>8} "
            f"{'Fy/hari':>7} {'VEL':>6} {'MOM':>5} {'APR7d':>9} {'DD24h':>7} {'UMUR':>5} {'LP'}")


if __name__ == "__main__":
    main()
