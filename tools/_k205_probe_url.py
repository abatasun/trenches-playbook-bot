# -*- coding: utf-8 -*-
# Probe: verifikasi format URL dexscreener utk alert K205 — /tokens/{addr} vs /pairs/{chain}/{addr}
# Termasuk token RH 64-hex yang kemarin 0 pairs via /tokens (jebakan K24).
import json, urllib.request

def probe(label, url):
    try:
        req = urllib.request.Request(url, headers={"Accept": "application/json", "User-Agent": "Mozilla/5.0"})
        d = json.loads(urllib.request.urlopen(req, timeout=15).read())
        pairs = d.get("pairs") or []
        pr = d.get("pair")
        if pairs:
            p = pairs[0]
            print(f"{label}: OK | chain={p.get('chainId')} liq=${(p.get('liquidity') or {}).get('usd')} n={len(pairs)}")
            return True
        if pr:
            print(f"{label}: OK | chain={pr.get('chainId')} liq=${(pr.get('liquidity') or {}).get('usd')} (pair)")
            return True
        print(f"{label}: kosong")
        return False
    except Exception as e:
        print(f"{label}: ERR {e}")
        return False

# token aktif RH: 0x6cb26c (masih di radar), 0xa61624 (B_MOMENTUM dilacak), WTH 0xb8fa80
for tok in ("0x6cb26c30326a4598489b34e4d2550d6455f16630",
            "0xa61624b32742ae0561b47dc507450e35a34a9bf5",
            "0xb8fa8010833463"):
    probe(f"token {tok[:10]}", f"https://api.dexscreener.com/latest/dex/tokens/{tok}")
# halaman web (bukan API) — format URL final di alert: dexscreener.com/{network}/{addr}
# untuk RH 64-hex perlu dicek apakah halaman web resolve. Cek via API search:
try:
    req = urllib.request.Request(
        "https://api.dexscreener.com/latest/dex/search?q=0x6cb26c30326a4598489b34e4d2550d6455f16630",
        headers={"Accept": "application/json", "User-Agent": "Mozilla/5.0"})
    d = json.loads(urllib.request.urlopen(req, timeout=15).read())
    pairs = d.get("pairs") or []
    if pairs:
        p = pairs[0]
        print(f"search 0x6cb26c: chain={p.get('chainId')} pairId={p.get('pairAddress','')[:18]} url_pair=/pairs/robinhood/{p.get('pairAddress','')[:18]}")
    else:
        print("search 0x6cb26c: kosong")
except Exception as e:
    print("search ERR", e)
