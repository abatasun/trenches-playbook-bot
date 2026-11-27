import json
import sys
import time
import urllib.error
import urllib.request

# Pool lama yang pasti ada (dipakai collector tadi)
POOL = "58oQChx4yWmvKdwLLZzBi4ChoCc2fqCUWBkwMihLYQo2"
BASE = "https://api.geckoterminal.com/api/v2"
URLS = [
    f"{BASE}/networks/solana/pools/{POOL}/ohlcv/hour?aggregate=4&limit=50",
    f"{BASE}/networks/solana/pools?page=2",
]


def hit(url, timeout=20):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 probe"})
    t0 = time.time()
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            r.read(200)
            return r.status, time.time() - t0
    except urllib.error.HTTPError as e:
        return e.code, time.time() - t0
    except Exception as e:
        return f"ERR:{type(e).__name__}", time.time() - t0


GAPS = [float(x) for x in sys.argv[1:]] or [2.0, 4.0, 8.0]
N = 6

for gap in GAPS:
    codes = []
    for i in range(N):
        st, dt = hit(URLS[i % len(URLS)])
        codes.append(st)
        if i < N - 1:
            time.sleep(gap)
    ok = sum(1 for c in codes if c == 200)
    print(f"gap={gap}s  ok={ok}/{N}  429={sum(1 for c in codes if c == 429)}  codes={codes}")
    time.sleep(gap)
