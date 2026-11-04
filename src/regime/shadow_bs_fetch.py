# -*- coding: utf-8 -*-
"""shadow_bs_fetch.py — K140 (04/11): fetch buy/sell txns DexScreener utk posisi
BARU SAJA di-ENTRY (async, dipanggil cycle BERIKUTNYA dgn usia <90 menit) lalu
snapshot rasio disimpan ke logs/regime_shadow_bs_entry.jsonl.

Desain disetujui operator (opsi 2): fetch TIDAK blocking cycle entry — dijalankan
di tick berikutnya atas daftar BUY muda (≤90 menit; window m15/h1 DS masih
merepresentasikan kondisi sekitar entry). Entry_ts & entry_px diambil dari
regime_entry_bars terbaru (sumber entry resmi engine).

Kontrak keselamatan (pola K137/K139):
  * LOG-ONLY, nol efek keputusan trading.
  * Fail-open: semua error ditelan; timeout pendek (8s); 1 call/token/entry
    (dedupe permanen per entry ts).
  * Rollback: config.shadow_bs_entry_enabled=False + restart (1 flag).
  * Rate-limit aman: ~1 call per BUY (entry frekuensi rendah: ±18-60/bulan),
    jauh di bawah budget DexScreener (300 req/menit).

Catatan retro 04/11: backfill historis TIDAK mungkin (window rolling ≤24j,
median age close = 524j) — snapshot hanya valid di momen entry. 3 sampel
terdekat: rasio "bagus" ≥1,5 tetap loss (n=3, tak decidabel) → threshold
ChatGPT ≥1,5 dinyatakan UNTESTED, menunggu data forward.
"""
from __future__ import annotations

import json
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PATH = ROOT / "logs" / "regime_shadow_bs_entry.jsonl"
EB_DIR = ROOT / "logs" / "regime_entry_bars"

# dedupe: entry ts (int) per token — 1 fetch per posisi, selamanya (selama proses hidup)
DONE: set = set()
DONE_MAX = 8192

_MAX_AGE_MIN = 90      # BUY lebih tua dari ini = skip (window DS tak lagi mewakili entry)
_TIMEOUT_S = 8


def _f(x):
    try:
        v = float(x)
        return v if v == v else None
    except Exception:
        return None


def _latest_unfetched_entry(max_age_min: int = _MAX_AGE_MIN) -> dict | None:
    """Entry BARU (≤max_age_min) yang belum di-fetch, dari regime_entry_bars terbaru."""
    try:
        now = time.time()
        best = None
        if not EB_DIR.exists():
            return None
        for f in EB_DIR.glob("*.json"):
            try:
                j = json.loads(f.read_text(encoding="utf-8"))
            except Exception:
                continue
            ets = _f(j.get("ts"))
            if not ets or now - ets > max_age_min * 60:
                continue
            k = (str(j.get("token", ""))[:16].lower(), int(ets))
            if k in DONE:
                continue
            if best is None or ets > best["ts"]:
                best = {
                    "ts": ets, "token16": str(j.get("token", ""))[:16].lower(),
                    "symbol": str(j.get("symbol", "")), "regime": str(j.get("regime", "")),
                    "entry_px": _f(j.get("entry_px")), "key": k,
                }
        return best
    except Exception:
        return None


def _fetch_ds_txns(full_addr: str) -> dict | None:
    """DexScreener pairs → pilih likuiditas terbesar → txns window + liq. Aman."""
    try:
        url = f"https://api.dexscreener.com/latest/dex/tokens/{full_addr}"
        req = urllib.request.Request(url, headers={"User-Agent": "curl/8"})
        with urllib.request.urlopen(req, timeout=_TIMEOUT_S) as resp:
            j = json.loads(resp.read().decode())
        pairs = j.get("pairs") or []
        if not pairs:
            return None
        best = max(pairs, key=lambda p: ((p.get("liquidity") or {}).get("usd") or 0))
        tx = best.get("txns") or {}
        out = {"liq_usd": (best.get("liquidity") or {}).get("usd")}
        for w in ("m5", "m15", "h1"):
            wtx = tx.get(w) or {}
            b, s = _f(wtx.get("buys")) or 0.0, _f(wtx.get("sells")) or 0.0
            out[f"bs_{w}"] = round(b / s, 2) if s else None   # None = 0 sell (tak terdefinisi)
            out[f"buys_{w}"], out[f"sells_{w}"] = b, s
        return out
    except Exception:
        return None


def _full_addr_of(token16: str) -> str | None:
    """Prefix 16-char → full addr dari regime_state/*.json (sumber address engine)."""
    try:
        for f in Path(str(EB_DIR).replace("regime_entry_bars", "regime_state")).glob(f"{token16}*.json"):
            return f.stem
        return None
    except Exception:
        return None


def sweep(cfg, now: float | None = None) -> dict | None:
    """Ambil MAKSIMAL 1 entry muda per panggilan → fetch DS → append log.
    Dipanggil engine tiap cycle (cycle 60 menit; BUY muda umumnya terkejar 1x)."""
    try:
        if not getattr(cfg, "shadow_bs_entry_enabled", False):
            return None
        ent = _latest_unfetched_entry()
        if not ent:
            return None
        k = ent["key"]
        DONE.add(k)
        if len(DONE) > DONE_MAX:
            DONE.clear()
        full = _full_addr_of(ent["token16"])
        ds = _fetch_ds_txns(full) if full else None
        row = {
            "ts": round(float(now if now is not None else time.time()), 1),
            "entry_ts": ent["ts"],
            "iso": time.strftime("%d/%m %H:%M:%S", time.localtime(float(now if now is not None else time.time()))),
            "token16": ent["token16"],
            "symbol": ent["symbol"],
            "regime": ent["regime"],
            "entry_px": ent["entry_px"],
            "fetch_delay_min": round(((now if now is not None else time.time()) - ent["ts"]) / 60, 1),
            "bs_m5": (ds or {}).get("bs_m5"),
            "bs_m15": (ds or {}).get("bs_m15"),
            "bs_h1": (ds or {}).get("bs_h1"),
            "buys_h1": (ds or {}).get("buys_h1"),
            "sells_h1": (ds or {}).get("sells_h1"),
            "liq_usd": (ds or {}).get("liq_usd"),
            "ds_ok": ds is not None,
        }
        with open(PATH, "a", encoding="utf-8") as f:
            f.write(json.dumps(row, ensure_ascii=True) + "\n")
        return row
    except Exception:
        return None


def reset() -> None:
    """Test helper."""
    DONE.clear()
