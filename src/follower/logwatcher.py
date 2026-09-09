# -*- coding: utf-8 -*-
"""K59 — L1-observasi Log-Watcher (mode rekam murni, TANPA eksekusi).

Mengukur kurva edge-decay: seberapa cepat & seberapa besar harga bergerak
setelah CurveBuy wallet shortlist — data untuk memutuskan apakah L1 penuh
(150ms + eksekusi) layak dibangun.

Mekanik:
- Polling eth_getLogs (topic CurveBuy ASLI dari Loxley chain.js) interval
  POLL_S detik, filter topics[1] = wallet shortlist.
- Tiap event baru: catat block_time vs detection_time (delay deteksi nyata)
  + harga market saat deteksi vs harga implier CurveBuy (quoteIn/tokensOut).
- Journal: logs/logwatcher_journal.csv (append, dedupe tx).

TANPA: eksekusi, private key, simulasi posisi. Murni observasi.
"""
from __future__ import annotations

import json
import os
import time
from datetime import datetime, timezone

import urllib.request

ROOT = (r"C:\Users\akunp\.cursor\projects\empty-window\trenches-playbook-bot")
RPC = "https://rpc.mainnet.chain.robinhood.com"
WALLETS_FILE = os.path.join(ROOT, "data", "follow_wallets.json")
JOURNAL = os.path.join(ROOT, "logs", "logwatcher_journal.csv")
STATE_FILE = os.path.join(ROOT, "data", "logwatcher_state.json")

# K59 REVISI: gunakan TRANSFER log dgn topics[2] = wallet shortlist — universal
# (mencakup curve pons v2, pool v4 post-graduation, dan router aggregator).
# CurveBuy/CurveSell topics (Loxley chain.js) TIDAK memuat trade via pool:
# verifikasi live: aa_AFeng 9 jam CurveBuy=0 padahal activity feed ada 20 tx.
TOPIC_TRANSFER = "0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef"
TOPIC_BUY = TOPIC_TRANSFER    # kompat: TOPIC_BUY/SELL deprecated (lihat scan_tick)
TOPIC_SELL = TOPIC_TRANSFER

POLL_S = 8          # detik antar polling (aman RPC publik; ~10.8K req/hari)
BLOCK_RANGE = 400   # block per query (RH block ~2s → ~13 menit window, overlap aman)


def _rpc(method: str, params: list, timeout: int = 15):
    body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params})
    req = urllib.request.Request(RPC, data=body.encode(),
                                 headers={"Content-Type": "application/json",
                                          "User-Agent": "Mozilla/5.0 (regime-logwatcher)"})
    d = json.loads(urllib.request.urlopen(req, timeout=timeout).read())
    if "error" in d:
        raise RuntimeError(str(d["error"]))
    return d["result"]


def latest_block() -> int:
    return int(_rpc("eth_blockNumber", []), 16)


def load_wallets(path: str | None = None) -> dict[str, str]:
    """addr(lower) → twitter tag. path None → WALLETS_FILE runtime."""
    path = path or WALLETS_FILE
    with open(path, encoding="utf-8") as f:
        wl = json.load(f)
    return {w["addr"].lower(): (w.get("twitter") or "anon") for w in wl}


def load_state(path: str = STATE_FILE) -> dict:
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    return {"last_block": None, "seen_tx": []}


def save_state(st: dict, path: str = STATE_FILE) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    st["seen_tx"] = st.get("seen_tx", [])[-2000:]
    with open(path, "w", encoding="utf-8") as f:
        json.dump(st, f)


def _journal_init(path: str = JOURNAL) -> None:
    if not os.path.exists(path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        import csv
        with open(path, "w", newline="", encoding="utf-8") as f:
            csv.writer(f).writerow(
                ["ts_detected", "wallet", "wallet_tag", "event", "curve", "tx",
                 "block", "block_time", "detect_delay_s", "wallet_px",
                 "market_px_at_detect", "px_drift_pct", "quote_eth"])


def journal_write(row: dict, path: str = JOURNAL) -> None:
    import csv
    _journal_init(path)
    with open(path, "a", newline="", encoding="utf-8") as f:
        csv.writer(f).writerow([
            f"{row['ts_detected']:.0f}", row["wallet"], row["wallet_tag"],
            row["event"], row["curve"], row["tx"], row["block"],
            f"{row['block_time']:.0f}", f"{row['detect_delay_s']:.0f}",
            f"{row['wallet_px']:.10f}" if row.get("wallet_px") else "",
            f"{row['market_px_at_detect']:.10f}" if row.get("market_px_at_detect") else "",
            f"{row['px_drift_pct']:.2f}" if row.get("px_drift_pct") is not None else "",
            f"{row.get('quote_eth', ''):.6f}" if row.get("quote_eth") else ""])


def scan_tick(wallets: dict[str, str], st: dict,
              journal_path: str = JOURNAL, now: float | None = None) -> list[dict]:
    """Satu tick: eth_getLogs sejak last_block, filter wallet shortlist, journal.
    Return rows baru."""
    now = now or time.time()
    latest = int(_rpc("eth_blockNumber", []), 16)
    last = st.get("last_block")
    if last is None:
        last = latest - BLOCK_RANGE  # start: window terakhir saja
    from_blk = max(1, min(last + 1, latest))  # K59: clamp ≥1 (test latest kecil)
    to_blk = latest
    if from_blk > to_blk:
        return []

    rows = []
    seen = set(st.get("seen_tx", []))
    # K59 REVISI: satu query Transfer dgn OR-filter topics[2] = semua shortlist wallet
    # (topics array posisi 2 bisa di-OR via list) — 1 call untuk semua wallet!
    wallet_filter = ["0x" + "0" * 24 + w[2:] for w in wallets]
    try:
        logs = _rpc("eth_getLogs", [{"fromBlock": hex(from_blk),
                                      "toBlock": hex(to_blk),
                                      "topics": [TOPIC_TRANSFER, None, wallet_filter]}])
    except Exception:
        return rows
    for lg in logs:
        tx = lg.get("transactionHash") or ""
        if tx in seen:
            continue
        seen.add(tx)
        # wallet = topics[2] (to address) — yang menerima token
        wallet = "0x" + (lg["topics"][2][-40:] if len(lg.get("topics", [])) > 2 else "0" * 40)
        tag = wallets.get(wallet.lower())
        if tag is None:
            continue
        blk = int(lg["blockNumber"], 16)
        try:
            blk_data = _rpc("eth_getBlockByNumber", [hex(blk), False])
            blk_time = int(blk_data["timestamp"], 16)
        except Exception:
            blk_time = now
        detect_delay = max(0.0, now - blk_time)
        data_words = [lg["data"][2:][i:i+64] for i in range(0, max(0, len(lg.get("data", "")) - 2), 64)]
        qty = 0.0
        try:
            if len(data_words) > 1:
                qty = int(data_words[1], 16) / 1e18
        except Exception:
            pass
        row = {"ts_detected": now, "wallet": wallet, "wallet_tag": tag,
               "event": "TRANSFER_IN", "curve": lg["address"], "tx": tx, "block": blk,
               "block_time": blk_time, "detect_delay_s": detect_delay,
               "wallet_px": None, "market_px_at_detect": None,
               "px_drift_pct": None, "quote_eth": qty}
        journal_write(row, journal_path)
        rows.append(row)
    st["last_block"] = to_blk
    st["seen_tx"] = list(seen)
    return rows


def run(watch_seconds: int | None = None, poll_s: int = POLL_S) -> int:
    """Loop utama: scan terus sampai watch_seconds habis (None = forever)."""
    wallets = load_wallets()
    st = load_state()
    start = time.time()
    n = 0
    while True:
        try:
            rows = scan_tick(wallets, st)
            save_state(st)
            n += len(rows)
            for r in rows:
                t = datetime.fromtimestamp(r["ts_detected"], tz=timezone.utc)
                print(f"[{t:%H:%M:%S}] {r['event']} {r['wallet_tag']:<16} "
                      f"delay={r['detect_delay_s']:.0f}s eth={r['quote_eth']:.3f}")
        except Exception as e:
            print(f"[logwatcher] tick err: {e}", flush=True)
        if watch_seconds is not None and time.time() - start >= watch_seconds:
            break
        time.sleep(poll_s)
    return n
