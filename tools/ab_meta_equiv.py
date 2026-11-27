import json
import os
import sys
import time
import urllib.request

sys.path.insert(0, r"D:\bots\trenches-playbook-bot\src")
os.chdir(r"D:\bots\trenches-playbook-bot")
from regime import engine as E  # noqa: E402
GB = "https://api.geckoterminal.com/api/v2"


def _get(u, tries=2):
    for i in range(tries):
        try:
            r = urllib.request.Request(u, headers={
                "User-Agent": "Mozilla/5.0", "Accept": "application/json"})
            with urllib.request.urlopen(r, timeout=20) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except Exception as ex:
            if i + 1 >= tries:
                return {"_err": str(ex)[:60]}
            time.sleep(5)
    return {"_err": "?"}


def gk(token):
    d = _get(f"{GB}/networks/solana/tokens/{token}/pools")
    if "_err" in d:
        return None, "err:" + d["_err"][:28]
    rows = d.get("data") or []
    if not rows:
        return None, "no_pool"
    rows = sorted(rows, key=lambda r: -float(
        (r.get("attributes") or {}).get("reserve_in_usd") or 0))
    a = rows[0].get("attributes") or {}
    return {"pool": (rows[0].get("id") or "").split("_")[-1],
            "fdv": float(a.get("fdv_usd") or 0),
            "liq": float(a.get("reserve_in_usd") or 0),
            "created": a.get("pool_created_at")}, "ok"


def main(n=25):
    d = json.load(open("data/gmgn_cache_info.json", encoding="utf-8"))
    toks = [k.split(":", 1)[1] for k in d if k.startswith("info|solana:")][:n]
    rows = []
    for t in toks:
        g, s = gk(t)
        time.sleep(6.0)
        p = E._ds_pool_payload(t, (g or {}).get("pool", "") or "", "solana")
        da = (p or {}).get("attributes") or {}
        fdv2 = float(da.get("fdv_usd") or 0)
        liq2 = float(da.get("reserve_in_usd") or 0)
        fdv1 = (g or {}).get("fdv", 0)
        liq1 = (g or {}).get("liq", 0)
        df = round(abs(fdv2 - fdv1) / fdv1 * 100, 1) if fdv1 else None
        dl = round(abs(liq2 - liq1) / liq1 * 100, 1) if liq1 else None
        rows.append({"tok": t[:12], "st": s, "fdv_g": round(fdv1),
                     "fdv_d": round(fdv2), "d_fdv": df,
                     "liq_g": round(liq1), "liq_d": round(liq2), "d_liq": dl})
        print(rows[-1])
    json.dump(rows, open("logs/ab_meta_equiv.json", "w", encoding="utf-8"), indent=1)
    ok = [r for r in rows if r["d_fdv"] is not None]
    flip = [r for r in ok if r["d_fdv"] > 20 or (r["d_liq"] or 0) > 20]
    print(f"SUMMARY n={len(rows)} ok={len(ok)} flips_gt20pct={len(flip)}")
    for r in flip:
        print("FLIP", r["tok"], r["d_fdv"], r["d_liq"])
    return flip


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 25)
