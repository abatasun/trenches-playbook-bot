import glob
import json
import os
import sys

sys.path.insert(0, r"D:\bots\trenches-playbook-bot\src")
os.chdir(r"D:\bots\trenches-playbook-bot")
from regime import engine as E  # noqa: E402
pools = []
for f in glob.glob(os.path.join("logs", "live_state", "*.json")):
    s = json.load(open(f, encoding="utf-8"))
    t = s.get("token")
    p = s.get("pool") or os.path.basename(f)[:-5]
    if t:
        pools.append((t, p))
print("universe", len(pools))
n0 = n_rej = n_ok = 0
rows = []
for t, p in pools:
    d = E._dexscreener_snapshot(t, pool_hint=p, network="solana")
    if not d:
        continue
    px, mc = d["price"], d["mcap"]
    if mc and mc > 0:
        n_ok += 1
        continue
    n0 += 1
    heu = px * 1e9
    if heu < 500000:
        n_rej += 1
    rows.append((t[:8], round(px, 9), round(heu)))
print("mcap ada:", n_ok, "| mcap nol:", n0, "| heuristik <500k:", n_rej)
for r in rows:
    print("  %s px=%s heu_mcap=%s" % r)
#A
