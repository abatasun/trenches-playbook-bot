import json
import os
import sys
import time
import urllib.request

sys.path.insert(0, r"D:\bots\trenches-playbook-bot\src")
os.chdir(r"D:\bots\trenches-playbook-bot")
from regime import engine as E  # noqa: E402

GB = "https://api.geckoterminal.com/api/v2"
UA = {"User-Agent": "Mozilla/5.0", "Accept": "application/json"}
def gget(u):
    try:
        r = urllib.request.Request(u, headers=UA)
        with urllib.request.urlopen(r, timeout=25) as f:
            return json.loads(f.read().decode("utf-8"))
    except Exception as ex:
        return {"_err": str(ex)[:70]}


def top_pools():
    d = gget(GB + "/networks/solana/pools?page=1")
    if "_err" in d:
        return [], d["_err"]
    return d.get("data") or [], "ok"
def main():
    rows, err = top_pools()
    print("gecko_pools=%d %s" % (len(rows), err))
    if not rows:
        return
    out = []
    for r in rows:
        a = r.get("attributes") or {}
        pool = (r.get("id") or "").split("_")[-1]
        mint = ((r.get("relationships") or {}).get("base_token") or {}).get("data", {}).get("id", "")
        mint = mint.split("_")[-1]
        p = E._ds_pool_payload(mint, pool, "solana")
        b = (p or {}).get("attributes") or {}
        g1 = float(a.get("fdv_usd") or 0)
        d1 = float(b.get("fdv_usd") or 0)
        g2 = float(a.get("reserve_in_usd") or 0)
        d2 = float(b.get("reserve_in_usd") or 0)
        df = round(abs(d1 - g1) / g1 * 100, 1) if g1 else None
        dl = round(abs(d2 - g2) / g2 * 100, 1) if g2 else None
        out.append({"pool": pool[:8], "g_fdv": round(g1), "d_fdv": round(d1),
                    "dfdv": df, "g_liq": round(g2), "d_liq": round(d2), "dliq": dl})
        print(out[-1])
        time.sleep(1.0)
    ok = [o for o in out if o["dfdv"] is not None]
    big = [o for o in ok if o["dfdv"] > 20 or (o["dliq"] or 0) > 20]
    json.dump(out, open("logs/ab_meta_equiv.json", "w", encoding="utf-8"), indent=1)
    med = sorted(o["dfdv"] for o in ok)[len(ok) // 2] if ok else None
    print("SUMMARY n=%d ok=%d median_dFdv=%s flip_gt20=%d" % (len(out), len(ok), med, len(big)))


if __name__ == "__main__":
    main()
