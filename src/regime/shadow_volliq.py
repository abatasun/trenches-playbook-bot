# -*- coding: utf-8 -*-
"""SHADOW-VOLLIQ (K243, 08/12) — snapshot vol24/liq/tx24 point-in-time saat BUY.
LOG-ONLY, NOL GATE (pola shadow_freshpump.py K242 & shadow_vr_entry.py K137).

Latar: docs/studi_gate_vol24_liq_0712.md — counterfactual gate vol24>liq pakai
data DexScreener hari-ini penuh survivorship bias (45% pasangan hilang). Temuan
kandidat: tx24 di rentang ~500-2000 = PF 1.5-2.5 (n kecil, 14 token). Satu-satunya
cara sahih menguji: catat vol24/liq/tx24 SAAT ENTRY (point-in-time), lalu analisis
forward dgn data lengkap.

Dua hipotesis yang diukur (prereg di file yang sama):
  H1 (operator): vol24 > liq = sehat → cek apakah lolos-group lebih profit
  H2 (temuan): tx24 500-2000 sweet spot → WR/PF lebih baik di rentang itu
  H3 (bonus): churn ekstrem tx24>=2000 = buruk

Baris per BUY (semua regime, token non-mayor):
  ts, iso, token16, symbol, regime, vol24, liq, tx24, ratio, entry_px, mcap_usd

Kontrak keselamatan:
  * TIDAK mengubah keputusan trading — hanya append JSON. Fail-open total.
  * Fetch dipacing 10 mnt/token (shared pacing dgn K242 pattern); error ditelan.
  * Non-blocking: fetch dijalankan inline tapi timeout 8s + 1 attempt.
  * Rollback: config.shadow_volliq_enabled=False + restart (1 flag).
"""
from __future__ import annotations

import json
import time
import urllib.request
import ssl
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PATH = ROOT / "logs" / "regime_shadow_volliq.jsonl"

SEEN: set = set()
SEEN_MAX = 4096
_LAST_FETCH: dict = {}          # token16 -> ts fetch terakhir
FETCH_GAP_S = 600.0             # pacing 10 menit/token
_ctx = ssl.create_default_context()
_ctx.check_hostname = False
_ctx.verify_mode = ssl.CERT_NONE


def _fetch_ds(token_addr: str) -> dict | None:
    """Snapshot DexScreener terbesar-by-liq utk token. Fail-open: None bila gagal."""
    try:
        url = f"https://api.dexscreener.com/latest/dex/tokens/{token_addr}"
        req = urllib.request.Request(url, headers={
            "Accept": "application/json", "User-Agent": "Mozilla/5.0"})
        d = json.loads(urllib.request.urlopen(req, timeout=8, context=_ctx).read())
        ps = d.get("pairs") or []
        if not ps:
            return None
        p = max(ps, key=lambda x: float((x.get("liquidity") or {}).get("usd") or 0))
        liq = float((p.get("liquidity") or {}).get("usd") or 0)
        v24 = float((p.get("volume") or {}).get("h24") or 0)
        tx = (p.get("txns") or {}).get("h24") or {}
        ntx = int(tx.get("buys") or 0) + int(tx.get("sells") or 0)
        return {"vol24": v24, "liq": liq, "tx24": ntx}
    except Exception:
        return None


def observe_buy(token16: str, symbol: str, regime: str, token_addr: str,
                entry_px=None, mcap_usd=None) -> dict | None:
    """Catat snapshot saat BUY. Fail-open, dedupe (token16, jam), pacing 10 mnt."""
    try:
        k = (str(token16), int(time.time() // 3600))
        if k in SEEN:
            return None
        SEEN.add(k)
        if len(SEEN) > SEEN_MAX:
            SEEN.clear()
        last = _LAST_FETCH.get(token16, 0.0)
        now = time.time()
        if now - last < FETCH_GAP_S:
            return None
        _LAST_FETCH[token16] = now

        d = _fetch_ds(token_addr)
        if not d or d.get("liq", 0) <= 0:
            return None
        row = {
            "ts": now,
            "iso": time.strftime("%d/%m %H:%M:%S"),
            "token16": str(token16)[:16],
            "symbol": (symbol or "")[:14],
            "regime": str(regime),
            "vol24": round(d["vol24"], 2),
            "liq": round(d["liq"], 2),
            "tx24": d["tx24"],
            "ratio": round(d["vol24"] / d["liq"], 4),
            "entry_px": entry_px,
            "mcap_usd": mcap_usd,
        }
        PATH.parent.mkdir(parents=True, exist_ok=True)
        with open(PATH, "a", encoding="utf-8") as f:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
        return row
    except Exception:
        return None
