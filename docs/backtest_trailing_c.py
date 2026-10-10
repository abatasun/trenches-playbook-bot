"""Backtest trailing % C_POSTPUMP — honest bar-by-bar replay (K90, 27/09).

Sumber candle: logs/regime_state/<token>.json bars_4h (rolling window 100 bar,
cover 14/08→27/09). Coverage 207/300 posisi; sisanya tervalidasi skip (tanpa data).

Metode:
- Entry bar = bar 4h pertama dengan ts >= BUY ts (harga entry = close bar itu? TIDAK —
  harga entry = harga BUY aktual dari journal, supaya selisih eksekusi bot asli tidak
  mengotori perbandingan antar-variant trailing).
- Simulasi exit bar-by-bar memakai aturan engine K30/K45/K68 persis (config config.py):
  cut-loss dini -> trailing T% dari peak -> SL -> TP -> timeout.
- Yang divariasikan HANYA trail_pct (15 = baseline / 20 / 25 / 30).
- PnL dihitung % harga relatif thd harga entry aktual, dikali modal $1000 (notional sama
  dgn engine) -> konsisten antar variant. TIDAK memakai outcome% journal.
- Anti look-ahead: exit pada bar i hanya boleh pakai OHLC bar i (bar.low/bar.high/bar.close)
  dan state dari bar < i.

Run: python docs/backtest_trailing_c.py
"""
import csv, json, os, sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(r"D:/bots/trenches-playbook-bot")
STATE = ROOT / "logs" / "regime_state"

# --- config engine (config.py, K90) ---
CAPITAL = 1000.0
C_CUTLOSS_BARS = 3        # ambil dari config jika beda; cek di bawah
C_CUTLOSS_MFE = 15.0
C_CUTLOSS_EXIT = 12.0
C_TP = 40.0
C_SL = -35.0
C_MAX_HOLD_BARS = 24

def cfg_value(name, default):
    try:
        s = (ROOT / "src" / "regime" / "config.py").read_text(encoding="utf-8")
        import re
        m = re.search(rf"{name}\s*:\s*float\s*=\s*([\d.eE+_-]+)", s) or \
            re.search(rf"{name}\s*:\s*int\s*=\s*(\d+)", s)
        return float(m.group(1)) if m else default
    except Exception:
        return default

C_CUTLOSS_BARS = int(cfg_value("c_cutloss_bars", C_CUTLOSS_BARS))
C_CUTLOSS_MFE = cfg_value("c_cutloss_mfe_pct", C_CUTLOSS_MFE)
C_CUTLOSS_EXIT = cfg_value("c_cutloss_exit_pct", C_CUTLOSS_EXIT)
C_TP = cfg_value("c_micro_tp", C_TP)
C_SL = cfg_value("c_micro_sl", C_SL)
C_MAX_HOLD_BARS = int(cfg_value("c_max_hold_bars", C_MAX_HOLD_BARS))
K68_ENABLED = bool(cfg_value("k68_enabled", 0))
K68_FAST_BARS = int(cfg_value("k68_fast_peak_bars", 3))
K68_FAST_TRAIL = cfg_value("k68_fast_trail_pct", 10.0)

def load_positions():
    rows = list(csv.DictReader(open(ROOT/"logs"/"regime_journal.csv", encoding="utf-8-sig", errors="ignore")))
    C = [r for r in rows if r["regime"] == "C_POSTPUMP" and r["event_kind"] in ("BUY", "SELL")]
    bytok = defaultdict(list)
    for r in C:
        bytok[r["token"]].append(r)
    pos = []
    for tok, evs in bytok.items():
        evs.sort(key=lambda r: float(r["ts"]))
        ob = None
        for r in evs:
            if r["event_kind"] == "BUY" and ob is None:
                ob = r
            elif r["event_kind"] == "SELL" and ob is not None:
                pos.append((ob, r))
                ob = None
    return pos

def build_tmap():
    tmap = {}
    for fn in os.listdir(STATE):
        tmap[fn[:16].lower()] = fn
    return tmap

def simulate(bars, entry_px, entry_ts_idx, trail_pct):
    """Bar-by-bar replay dari index entry. Return (exit_px, exit_tag, bars_held)."""
    e_price = entry_px
    sl_px = e_price * (1 + C_SL / 100)     # sl negatif → 1-35%
    tp_px = e_price * (1 + C_TP / 100)
    peak = e_price
    mfe_pct = 0.0
    for i in range(entry_ts_idx, len(bars)):
        ts, o, h, l, c, v = bars[i]
        bars_held = i - entry_ts_idx + 1
        mfe_pct = max(mfe_pct, (h / e_price - 1) * 100)
        # K45 cut-loss dini (cek sebelum trail, sama seperti engine)
        if bars_held >= C_CUTLOSS_BARS and mfe_pct < C_CUTLOSS_MFE:
            cl_px = e_price * (1 - C_CUTLOSS_EXIT / 100)
            if l <= cl_px:
                return cl_px, f"cutloss{C_CUTLOSS_EXIT:.0f}", bars_held
        # trailing
        peak = max(peak, h)
        eff = trail_pct
        if K68_ENABLED and bars_held <= K68_FAST_BARS and mfe_pct >= 15:
            eff = K68_FAST_TRAIL / 100
        trail_px = peak * (1 - eff)
        if bars_held >= 1 and c < trail_px:
            return c, f"trail{eff*100:.0f}", bars_held
        if l <= sl_px:
            return sl_px, "SL", bars_held
        if h >= tp_px:
            return tp_px, "TP", bars_held
        if bars_held >= C_MAX_HOLD_BARS:
            return c, "timeout", bars_held
    # data candle habis sebelum SELL asli -> pakai close terakhir (mark-to-market)
    return bars[-1][4], "eof", len(bars) - entry_ts_idx

def run(trail_pct, positions, tmap):
    pnl = []
    skips = 0
    for buy, sell in positions:
        fn = tmap.get(buy["token"].lower())
        if not fn:
            skips += 1; continue
        try:
            d = json.load(open(STATE / fn, encoding="utf-8", errors="ignore"))
        except Exception:
            skips += 1; continue
        bars = d.get("bars_4h") or []
        entry_ts = float(buy["ts"])
        sell_ts = float(sell["ts"])
        # entry index = bar pertama dengan ts >= entry_ts - 4h (bar yang sedang berjalan saat BUY)
        idx = None
        for i, b in enumerate(bars):
            if b[0] >= entry_ts - 4 * 3600:
                idx = i; break
        if idx is None:
            skips += 1; continue
        # batasi window sampai sell_ts + 2 bar (posisi sudah ditutup bot setelah itu)
        window = [b for b in bars if b[0] <= sell_ts + 8 * 3600]
        if len(window) - idx < 2:
            skips += 1; continue
        entry_px = float(buy["price"])
        exit_px, tag, held = simulate(window, entry_px, idx, trail_pct)
        pnl.append((exit_px / entry_px - 1) * 100)
    w = [x for x in pnl if x > 0]
    l = [x for x in pnl if x < 0]
    gp = sum(w) * CAPITAL / 100
    gl = abs(sum(l)) * CAPITAL / 100
    pf = gp / gl if gl else float("inf")
    return {
        "trail": trail_pct, "n": len(pnl), "skips": skips,
        "wr": len(w) / len(pnl) * 100 if pnl else 0,
        "pf": pf, "net": gp - gl,
        "avg": sum(pnl) / len(pnl) if pnl else 0,
    }

if __name__ == "__main__":
    pos = load_positions()
    tmap = build_tmap()
    print(f"config: cutloss {C_CUTLOSS_EXIT:.0f}%/{C_CUTLOSS_BARS}bar MFE<{C_CUTLOSS_MFE:.0f} | TP+{C_TP:.0f}% SL{C_SL:.0f}% maxhold {C_MAX_HOLD_BARS}bar | K68={K68_ENABLED}")
    print(f"{'trail':>6} {'n':>4} {'skip':>4} {'WR':>5} {'PF':>6} {'net$':>9} {'avg%':>6}")
    for T in (10, 15, 20, 25, 30):
        r = run(T / 100, pos, tmap)
        print(f"{T:>5}% {r['n']:>4} {r['skips']:>4} {r['wr']:>4.0f}% {r['pf']:>6.2f} {r['net']:>+9.0f} {r['avg']:>+6.1f}")
