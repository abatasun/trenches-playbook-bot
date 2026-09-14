"""Laporan eksposur gabungan fleet — ETH vs alt vs USDC across semua bot.

Deteksi risiko korelasi: berapa bot yang long aset sama, berapa % portfolio
terkonsentrasi. Output: ringkasan terminal singkat (cron harian).

PAPER ONLY. Read-only terhadap state files.
"""
from __future__ import annotations

import json
import time
from pathlib import Path

ETH_BASE = Path(r"C:\Users\akunp\.cursor\projects\empty-window\eth-usdc-base-bot")
TRN_BASE = Path(r"C:\Users\akunp\.cursor\projects\empty-window\trenches-playbook-bot")

# Harga fallback terakhir (diperbarui dari Gecko saat fetch berhasil; kalau gagal
# pakai harga terakhir yang tersimpan di file harga agar laporan tetap jalan)
PRICE_CACHE = TRN_BASE / "data" / "x_monitor" / "price_cache.json"


def _eth_price() -> float:
    try:
        from urllib.request import Request, urlopen
        req = Request("https://api.geckoterminal.com/api/v2/networks/robinhood/tokens/0x5fc5360d0400a0fd4f2af552add042d716f1d168",
                      headers={"Accept": "application/json"})
        with urlopen(req, timeout=15) as resp:
            j = json.loads(resp.read().decode())
        px = float(j["data"]["attributes"]["price_usd"] or 0)
        if px > 0:
            PRICE_CACHE.parent.mkdir(parents=True, exist_ok=True)
            PRICE_CACHE.write_text(json.dumps({"eth": px, "ts": time.time()}))
            return px
    except Exception:
        pass
    try:
        return float(json.loads(PRICE_CACHE.read_text()).get("eth") or 2436.0)
    except Exception:
        return 2436.0


def _read_json(p: Path) -> dict:
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except Exception:
        return {}


def collect() -> dict:
    """Kumpulkan eksposur semua bot. Return {bot: {asset: usd}}."""
    px = _eth_price()
    out: dict[str, dict[str, float]] = {}

    # Swing
    s = _read_json(ETH_BASE / "logs" / "swing_state.json").get("paper_portfolio") or {}
    out["Swing"] = {"ETH": s.get("eth", 0.0) * px, "USDC": s.get("usdc", 0.0)}

    # DCF
    d = _read_json(ETH_BASE / "logs" / "daily_cashflow_state.json")
    out["DCF"] = {"ETH": d.get("eth", 0.0) * px, "USDC": d.get("usdc", 0.0)}

    # AR v2 (cash + posisi qty — nilai posisi per aset butuh harga; pakai cost basis
    # entry sebagai aproksimasi yang konsisten antar-run)
    a = _read_json(ETH_BASE / "logs" / "ar_v2_state.json")
    ar = {"USDC": float(a.get("cash") or 0.0)}
    qty = a.get("qty") or {}
    entry = a.get("entry") or {}
    for sym, q in qty.items():
        e = float(entry.get(sym) or 0.0)
        val = q * e if e else 0.0
        key = "ETH" if sym == "ETH" else f"ALT:{sym}"
        ar[key] = ar.get(key, 0.0) + val
    out["AR v2"] = ar

    # Breakout (paused tapi tetap dilaporkan)
    b = _read_json(ETH_BASE / "logs" / "breakout_hunter_state.json")
    out["Breakout"] = {"ETH": float(b.get("paper_eth") or 0.0) * px,
                       "USDC": float(b.get("paper_usdc") or 0.0)}

    # LP Yield
    lp = _read_json(TRN_BASE / "logs" / "lp_yield_state.json")
    pos = lp.get("position") or {}
    if float(pos.get("usdc_in") or 0) > 0:
        # LP posisi ≈ separuh USDG (≈USDC) + separuh NET (ALT)
        u = float(pos.get("usdc_in") or 0.0)
        pv = float(lp.get("position_value_usd") or u)  # fallback cost
        out["LP Yield"] = {"USDC": pv / 2, "ALT:NET": pv / 2}
        out["LP Yield"]["USDC"] += float(lp.get("capital_usdc") or 0.0)
    else:
        out["LP Yield"] = {"USDC": 6000.0}  # belum deposit

    # Trenches (equity fixed $2.000, posisi open jika ada journal)
    out["Trenches"] = {"USDC": 2000.0}

    return out


def main() -> int:
    book = collect()
    total = sum(sum(v.values()) for v in book.values())
    if total <= 0:
        print("lp_exposure: tidak ada data state")
        return 0

    # agregat per aset
    agg: dict[str, float] = {}
    for bot, assets in book.items():
        for k, v in assets.items():
            agg[k] = agg.get(k, 0.0) + v

    # count bot long per aset (non-USDC, non-negligible)
    long_counts: dict[str, int] = {}
    for bot, assets in book.items():
        for k, v in assets.items():
            if k != "USDC" and v > 50:  # >$50 = dianggap long
                long_counts[k] = long_counts.get(k, 0) + 1

    lines = [f"📊 EKSPOSUR GABUNGAN FLEET — {time.strftime('%d/%m %H:%M')}",
             f"Total: ${total:,.0f}", ""]
    for k, v in sorted(agg.items(), key=lambda x: -x[1]):
        pct = v / total * 100
        flag = ""
        if k == "USDC":
            flag = " (reserve)"
        elif pct > 25:
            flag = " ⚠️ KONSENTRASI"
        lines.append(f"  {k:<12} ${v:>9,.0f}  {pct:>5.1f}%  bots-long={long_counts.get(k, 0)}{flag}")

    # korelasi flag: >=3 bot long aset sama
    for k, n in long_counts.items():
        if n >= 3:
            lines.append(f"  ⚠️ {n} bot long {k} sekaligus — korelasi risiko")

    # mdd-ish: health check state freshness
    import os
    stale = []
    for name, p in [("Swing", ETH_BASE / "logs" / "swing_state.json"),
                    ("DCF", ETH_BASE / "logs" / "daily_cashflow_state.json"),
                    ("AR v2", ETH_BASE / "logs" / "ar_v2_state.json")]:
        try:
            age_h = (time.time() - os.path.getmtime(p)) / 3600
            if age_h > 8:
                stale.append(f"{name} ({age_h:.0f}h)")
        except Exception:
            stale.append(f"{name} (?)")
    if stale:
        lines.append(f"  ⚠️ state stale: {', '.join(stale)}")

    report = "\n".join(lines)
    print(report)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
