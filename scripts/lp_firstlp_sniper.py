#!/usr/bin/env python3
"""
First-LP Sniper Watcher — Robinhood 4663 (paper mode)
=====================================================
Mendengarkan event Initialize di PoolManager Uniswap V4 (0x8366...0951).
Tiap pool baru yang lahir: filter pasangan USDG, catat, tampilkan alert.
MODE PAPER: TIDAK membuka posisi. Hanya mendeteksi + mencatat + estimasi
share yang akan didapat kalau kita masuk first LP.

Kandidat paper-entry dicatat di data/lp_firstlp_watcher.json:
  pool baru USDG-x -> kandidat (menunggu konfirmasi token meme + fee tier).

Pakai:
  python scripts/lp_firstlp_sniper.py --watch 300   # dengarkan 5 menit
  python scripts/lp_firstlp_sniper.py --watch 3600 --interval 3
  python scripts/lp_firstlp_sniper.py --status      # lihat hasil deteksi
"""
import sys, json, time, argparse, os, urllib.request, ssl

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

HERE = os.path.dirname(os.path.abspath(__file__))
STATE_PATH = os.path.join(HERE, "..", "data", "lp_firstlp_watcher.json")
RPC = "https://4663.rpc.thirdweb.com"
# fallback (urutan coba): thirdweb sering 429 per-IP; publicnode stress-test 10/10 OK (28/10)
RPC_FALLBACKS = [
    "https://robinhood-rpc.publicnode.com",
    "https://robinhood.daybreak-rpc.network",
    "https://lb.routeme.sh/rpc/evm/4663",
]
PM = "0x8366a39cc670b4001a1121b8f6a443a643e40951"
USDG = "0x5fc5360d0400a0fd4f2af552add042d716f1d168"
ETH_PSEUDO = "0xeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeee"
TOPIC_INIT = "0xdd466e674ea557f56295e2d0218a125ea4b4f0f6f3307b95f85e6110838d6438"

ctx = ssl.create_default_context(); ctx.check_hostname=False; ctx.verify_mode=ssl.CERT_NONE


def rpc(method, params, tries=4):
    for t in range(tries):
        # t=0: primary; t>=1: failover merata ke fallback (round-robin by attempt)
        targets = [RPC] if t == 0 else [RPC_FALLBACKS[(t - 1) % len(RPC_FALLBACKS)]]
        try:
            req = urllib.request.Request(targets[0], data=json.dumps({"jsonrpc":"2.0","id":1,"method":method,"params":params}).encode(),
                                         headers={"Content-Type":"application/json","User-Agent":"Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=40, context=ctx) as r:
                d = json.loads(r.read())
            if isinstance(d, dict) and "error" in d:
                raise RuntimeError(str(d["error"])[:120])
            return d["result"]
        except Exception as e:
            if "429" in str(e) and t < tries-1:
                time.sleep(2.0*(t+1))
            else:
                raise


def load_state():
    if os.path.exists(STATE_PATH):
        return json.load(open(STATE_PATH))
    return {"pools": {}, "stats": {"seen": 0, "usdg_pairs": 0, "first_seen": time.time()}}


def save_state(st):
    os.makedirs(os.path.dirname(STATE_PATH), exist_ok=True)
    json.dump(st, open(STATE_PATH, "w"), indent=1)


def decode_init(log):
    """Initialize(PoolId indexed id, Currency indexed c0, Currency indexed c1,
    uint24 fee, int24 tickSpacing, IHooks hooks, uint160 sqrtPriceX96, int24 tick)
    topics = [topic0, poolId, c0, c1]; data = [fee, tickSpacing, hooks, sqrtP, tick]
    fee >= 0x800000 => dynamic fee (hook)."""
    topics = log["topics"]
    if len(topics) < 4:
        return None
    data = log["data"][2:]
    words = [data[i*64:(i+1)*64] for i in range(len(data)//64)]
    if len(words) < 5:
        return None
    c0 = "0x" + topics[2][-40:]
    c1 = "0x" + topics[3][-40:]
    fee_raw = int(words[0], 16)
    dynamic_fee = fee_raw >= 0x800000
    tick_spacing = int.from_bytes(bytes.fromhex(words[1]), signed=True)
    hooks = "0x" + words[2][-40:]
    sqrt_p = int(words[3], 16)
    tick = int.from_bytes(bytes.fromhex(words[4]), signed=True)
    return {"poolId": topics[1], "c0": c0, "c1": c1, "feePips": fee_raw,
            "dynamicFee": dynamic_fee,
            "tickSpacing": tick_spacing, "hooks": hooks, "sqrtP": sqrt_p, "tick": tick,
            "block": int(log["blockNumber"], 16), "tx": log["transactionHash"]}


def classify(info):
    is_usdg = (info["c0"].lower() == USDG or info["c1"].lower() == USDG)
    meme = None
    if info["c0"].lower() == USDG:
        meme = info["c1"]
    elif info["c1"].lower() == USDG:
        meme = info["c0"]
    is_eth = (info["c0"] == ETH_PSEUDO or info["c1"] == ETH_PSEUDO)
    hooked = info["hooks"] != "0x" + "0"*40
    return is_usdg, meme, is_eth, hooked


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--watch", type=int, default=300, help="durasi dengar (detik)")
    ap.add_argument("--interval", type=float, default=2.5, help="poll per blok (detik)")
    ap.add_argument("--status", action="store_true")
    args = ap.parse_args()

    st = load_state()
    if args.status:
        pools = st["pools"]
        print(f"First-LP Sniper Watcher — {len(pools)} pool terpantau "
              f"(USDG pairs: {st['stats']['usdg_pairs']}, total init: {st['stats']['seen']})")
        usdg = [(k, v) for k, v in pools.items() if v.get("isUsdg")]
        usdg.sort(key=lambda x: -x[1]["block"])
        for k, v in usdg[:20]:
            age = (time.time() - v["firstSeen"])/60
            print(f"  blk {v['block']:,} fee {v['feePips']/100:.2f}% ts {v['tickSpacing']} "
                  f"{'HOOK' if v['hooked'] else 'free'} meme {v['meme'][:10]} ({age:.0f}m lalu)")
        return

    # posisi blok awal: dari blok terakhir terpantau +1, atau latest
    latest = int(rpc("eth_blockNumber", []), 16)
    if st["stats"]["seen"] == 0:
        start_blk = latest
    else:
        seen_blocks = [v["block"] for v in st["pools"].values()]
        start_blk = max(seen_blocks) + 1 if seen_blocks else latest
    print(f"watch {args.watch}s dari blok {start_blk:,} (interval {args.interval}s)")
    t0 = time.time()
    cur = start_blk
    new_usdg = 0
    latest_seen = int(rpc("eth_blockNumber", []), 16)
    cur = min(cur, latest_seen - 3)  # lag aman 3 blok (finality lokal)
    while time.time() - t0 < args.watch:
        try:
            latest_now = int(rpc("eth_blockNumber", []), 16)
            hi = min(cur + 20, latest_now - 3)   # batch 20 blok
            if hi < cur:
                time.sleep(args.interval)
                continue
            logs = rpc("eth_getLogs", [{"address": PM, "fromBlock": hex(cur),
                                        "toBlock": hex(hi), "topics": [TOPIC_INIT]}])
            for log in logs:
                info = decode_init(log)
                if not info:
                    continue
                pid = info["poolId"]
                if pid in st["pools"]:
                    continue
                is_usdg, meme, is_eth, hooked = classify(info)
                st["stats"]["seen"] += 1
                if is_usdg:
                    st["stats"]["usdg_pairs"] += 1
                    new_usdg += 1
                    age_s = 0
                    feetxt = "dyn" if info["dynamicFee"] else f"{info['feePips']/1e6*100:.2f}%"
                    print(f"  *** POOL BARU USDG: fee {feetxt} ts {info['tickSpacing']} "
                          f"{'HOOK' if hooked else 'free'} meme {(meme or '')[:12]} blk {info['block']:,}")
                st["pools"][pid] = {
                    "block": info["block"], "tx": info["tx"],
                    "c0": info["c0"], "c1": info["c1"],
                    "meme": meme if is_usdg else None, "isUsdg": is_usdg, "isEth": is_eth,
                    "feePips": info["feePips"], "dynamicFee": info["dynamicFee"],
                    "tickSpacing": info["tickSpacing"],
                    "hooked": hooked, "sqrtP": info["sqrtP"], "tick": info["tick"],
                    "firstSeen": time.time(),
                }
            cur = hi + 1
            if cur % 100 < 20:
                save_state(st)
            time.sleep(args.interval)
        except KeyboardInterrupt:
            break
        except Exception as e:
            time.sleep(1.5)
    save_state(st)
    print(f"\nselesai: +{new_usdg} pool USDG baru | total init {st['stats']['seen']} "
          f"| USDG pairs {st['stats']['usdg_pairs']} | state: {STATE_PATH}")


if __name__ == "__main__":
    main()
