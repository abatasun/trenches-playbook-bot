#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Fill-Forward Recorder (K250) — pengukur biaya realita eksekusi paper.

Masalah yang dijawab: paper playbook SOL eksekusi di harga snapshot poll 5/15
menit (ev.price_usd). Live harus kirim tx di momen volatilitas tinggi. Selisih
harga poll vs harga live saat itu = biaya realita yang selama ini hanya
diasumsikan 3,5% RT. Modul ini MENGUKUR, bukan menebak.

Logika (fire-and-forget, TIDAK mengubah keputusan/eksekusi paper):
  1. Runner memanggil record_event() SETELAH _journal() BUY/SELL — non-blocking.
  2. Worker thread fetch harga live: Gecko /quote/v2 (price built-in, kuota
     sama dgn runner) -> fallback DexScreener tokens?addresses= (batch, tanpa key).
  3. Tiap sampel ditulis baris JSONL ke logs/fill_forward/<network>.jsonl
     + ringkas di logs/fill_forward/<network>_summary.json.

Kill switch: env TRENCHES_FF_OFF=1 -> semua fungsi no-op (instan).
Fail-safe: exception apa pun di dalam recorder TIDAK BOLEH sampai ke runner.
"""
from __future__ import annotations

import json
import os
import threading
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "logs" / "fill_forward"

MAX_LATENCY_S = 45.0        # sampel live yang diambil terlambat > ini ditandai
SAMPLE_TIMES = (0.0, 30.0, 120.0)  # detik setelah event: t0, +30s, +2m
QUEUE_MAX = 64              # antrean worker per-network (bounded)
SUMMARY_MAX_EVENTS = 512    # event yang dihitung ringkasannya
DRAIN_TIMEOUT_S = 150.0     # batas tunggu shutdown (runner single-pass)


def _ts() -> float:
    return time.time()


def _now_str(ts: float) -> str:
    return time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(ts))


def _http_json(url: str, timeout: float = 8.0):
    req = urllib.request.Request(url, headers={
        "User-Agent": "trenches-ff-recorder/1.0",
        "Accept": "application/json",
    })
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8", errors="replace"))


# ── sumber harga live (gecko dulu — kuota sama dgn runner; fallback dexscreener)

def _price_gecko(network: str, token: str):
    net = "solana" if network == "solana" else network
    url = (f"https://api.geckoterminal.com/api/v2/networks/{net}"
           f"/tokens/{token}/pools?sort=h24_volume_usd_desc")
    d = _http_json(url)
    data = d.get("data") or []
    for pool in data[:3]:
        rel = pool.get("attributes", {}).get("base_token_price_usd")
        if rel:
            try:
                return float(rel), "gecko"
            except (TypeError, ValueError):
                continue
    return None, None


def _price_dexscreener(network: str, token: str):
    url = f"https://api.dexscreener.com/tokens/v1/{network}/{token}"
    d = _http_json(url)
    best = None
    for pair in (d or []):
        try:
            px = float(pair.get("priceUsd") or 0)
            liq = float((pair.get("liquidity") or {}).get("usd") or 0)
            vol = float((pair.get("volume") or {}).get("h24") or 0)
        except (TypeError, ValueError):
            continue
        if px <= 0:
            continue
        rank = (liq or 0) + 0.1 * (vol or 0)
        if best is None or rank > best[0]:
            best = (rank, px, pair.get("dexId"))
    if best:
        return best[1], f"dexscreener:{best[2]}"
    return None, None


def fetch_live_price(network: str, token: str):
    """Harga live USD token sekarang. Return (price|None, source|None)."""
    for fn in (_price_gecko, _price_dexscreener):
        try:
            px, src = fn(network, token)
            if px:
                return px, src
        except Exception:
            continue
    return None, None


# ── persistence

def _append_jsonl(path: Path, obj: dict):
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(obj, ensure_ascii=False) + "\n")


def _update_summary(network: str):
    path = OUT_DIR / f"{network}.jsonl"
    events = {}
    with open(path, encoding="utf-8") as f:
        for line in f:
            try:
                rec = json.loads(line)
            except Exception:
                continue
            key = (rec.get("event_ts"), rec.get("token"), rec.get("side"))
            ev = events.setdefault(key, {"token": rec.get("token"),
                                         "side": rec.get("side"),
                                         "event_ts": rec.get("event_ts"),
                                         "poll_price": rec.get("poll_price"),
                                         "samples": {}})
            s = rec.get("sample_s")
            if s is not None and rec.get("live_price"):
                st = ev["samples"].setdefault(int(s), [])
                st.append({"t": rec.get("live_ts"), "px": rec.get("live_price")})
    rows = []
    for ev in events.values():
        base = None
        if ev["samples"].get(0):
            base = sum(x["px"] for x in ev["samples"][0]) / len(ev["samples"][0])
        if base is None:
            base = ev.get("poll_price")
        if not base:
            continue
        row = {"token": ev["token"], "side": ev["side"],
               "event_ts": ev["event_ts"], "poll_price": ev["poll_price"]}
        for s in SAMPLE_TIMES:
            arr = ev["samples"].get(int(s))
            if not arr:
                continue
            # sampel terdekat dgn target waktu (bukan rata2 — antar-sampel bisa jauh)
            tgt = ev["event_ts"] + s
            nearest = min(arr, key=lambda x: abs(x["t"] - tgt))
            dt = nearest["t"] - tgt
            if abs(dt) > 60.0:
                continue
            row[f"live_s{int(s)}"] = nearest["px"]
            row[f"drift_s{int(s)}_bp"] = (nearest["px"] - base) / base * 10000.0
        if "live_s0" in row:
            row["poll_vs_live_bp"] = (base - (ev.get("poll_price") or base)) \
                / (ev.get("poll_price") or base) * 10000.0
        rows.append(row)
    rows.sort(key=lambda r: r.get("event_ts") or 0)
    rows = rows[-SUMMARY_MAX_EVENTS:]

    def _agg(side_prefix):
        vals = [abs(r[f"drift_s{int(s)}_bp"]) for r in rows
                if r["side"].startswith(side_prefix) and f"drift_s{int(s)}_bp" in r]
        if not vals:
            return None
        vals.sort()
        n = len(vals)
        med = vals[n // 2] if n % 2 else (vals[n // 2 - 1] + vals[n // 2]) / 2
        return {"n": n, "median_bp": round(med, 1), "p80_bp": round(vals[int(n * 0.8)], 1),
                "max_bp": round(vals[-1], 1)}

    out = {"updated": _now_str(_ts()), "events": len(rows)}
    for s in SAMPLE_TIMES:
        a1 = _agg("BUY")
        a2 = _agg("SELL")
        break
    for s in SAMPLE_TIMES:
        key = f"s{int(s)}"
        agg_b = [abs(r[f"drift_s{int(s)}_bp"]) for r in rows
                 if r["side"].startswith("BUY") and f"drift_s{int(s)}_bp" in r]
        agg_s = [abs(r[f"drift_s{int(s)}_bp"]) for r in rows
                 if r["side"].startswith("SELL") and f"drift_s{int(s)}_bp" in r]
        for label, arr in (("BUY", agg_b), ("SELL", agg_s)):
            if arr:
                arr.sort()
                n = len(arr)
                med = arr[n // 2] if n % 2 else (arr[n // 2 - 1] + arr[n // 2]) / 2
                out.setdefault(label, {})[key] = {
                    "n": n, "median_bp": round(med, 1),
                    "p80_bp": round(arr[min(int(n * 0.8), n - 1)], 1),
                    "max_bp": round(arr[-1], 1)}
    (OUT_DIR / f"{network}_summary.json").write_text(
        json.dumps(out, indent=1), encoding="utf-8")


# ── worker

class _Worker:
    def __init__(self, network: str):
        self.network = network
        self.q = []
        self.lock = threading.Lock()
        self.wake = threading.Event()
        self.stop = False
        self.path = OUT_DIR / f"{network}.jsonl"
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        # Non-daemon: runner ini single-pass (python keluar tiap cycle) — thread
        # daemon akan dibunuh bersama interpreter dan sampel +30s/+120s hilang.
        # shutdown() men-drain dengan batas waktu supaya exit tetap ringkas.
        self.t = threading.Thread(target=self._run, daemon=False,
                                  name=f"ff-recorder-{network}")
        self.t.start()

    def shutdown(self, timeout: float = DRAIN_TIMEOUT_S):
        """Minta worker selesai setelah antrean kosong, tunggu terbatas."""
        try:
            self.stop = True
            self.wake.set()
            self.t.join(timeout=timeout)
        except Exception:
            pass

    def enqueue(self, item: dict):
        with self.lock:
            if len(self.q) >= QUEUE_MAX:
                self.q.pop(0)  # buang tertua — recorder bukan bottleneck
            self.q.append(item)
        self.wake.set()

    def _run(self):
        while True:
            self.wake.wait(timeout=5.0)
            self.wake.clear()
            with self.lock:
                pending, self.q = self.q, []
            if self.stop and len(pending) > 8:
                pending = pending[:8]  # shutdown: hemat waktu, sisanya dibuang
            for item in pending:
                self._sample(item)
            if pending:
                try:
                    _update_summary(self.network)
                except Exception:
                    pass
            if self.stop:
                return

    def _sample(self, item: dict):
        network, token = item["network"], item["token"]
        ev_ts, side, poll_px = item["event_ts"], item["side"], item["poll_price"]
        for s in SAMPLE_TIMES:
            tgt = ev_ts + s
            wait = tgt - _ts()
            if wait > 0:
                if self.wake.wait(timeout=min(wait, 60.0)):
                    break  # event baru masuk — jangan blokir sampel lama
                self.wake.clear()
            px, src = fetch_live_price(network, token)
            rec = {"ts": _now_str(_ts()), "event_ts": ev_ts,
                   "token": token, "side": side, "sample_s": int(s),
                   "poll_price": poll_px, "live_price": px,
                   "live_ts": _ts(), "latency_s": round(_ts() - tgt, 1),
                   "src": src}
            if px and poll_px:
                rec["delta_pct"] = (px - poll_px) / poll_px  # + = live lebih mahal
            if px and abs(_ts() - tgt) > MAX_LATENCY_S:
                rec["late"] = True
            try:
                _append_jsonl(self.path, rec)
            except Exception:
                return  # disk error: hentikan sampling event ini, jangan crash


def shutdown_all(timeout: float = DRAIN_TIMEOUT_S):
    """Drain semua worker (dipanggil runner saat exit). TIDAK PERNAH raise."""
    try:
        with _WORKERS_LOCK:
            workers = list(_WORKERS.values())
        for w in workers:
            w.shutdown(timeout=timeout)
    except Exception:
        pass


_WORKERS: dict = {}
_WORKERS_LOCK = threading.Lock()


def _worker(network: str) -> _Worker:
    with _WORKERS_LOCK:
        w = _WORKERS.get(network)
        if w is None:
            w = _Worker(network)
            _WORKERS[network] = w
        return w


def record_event(network: str, token: str, side: str, event_ts: float,
                 poll_price: float):
    """API publik: catat event BUY/SELL utk pengukuran fill-forward.

    TIDAK PERNAH raise. No-op kalau TRENCHES_FF_OFF=1 atau data kurang.
    side: "BUY_TRANCHE" | "SELL_TP" | ... (diawali BUY/SELL).
    """
    try:
        if os.environ.get("TRENCHES_FF_OFF"):
            return
        if not token or not poll_price or poll_price <= 0 or not event_ts:
            return
        if not (side or "").startswith(("BUY", "SELL")):
            return
        if _ts() - event_ts > 900:  # event basi (>15 mnt lalu) — skip
            return
        _worker(network).enqueue({
            "network": network, "token": token, "side": side,
            "event_ts": float(event_ts), "poll_price": float(poll_price),
        })
    except Exception:
        pass
