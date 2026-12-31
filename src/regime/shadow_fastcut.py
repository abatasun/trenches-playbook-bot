# -*- coding: utf-8 -*-
"""shadow_fastcut.py — K262 (31/12): bayangan "dead-entry fast-cut" di jalur live.
LOG-ONLY, NOL GATE (pola shadow_microtp.py K167 / shadow_exit.py K134-shadow).

Latar (kajian exit fase-3 31/12, jurnal 30 hari n=292 SELL): 105 SELL kalah
via NOMFE Σ-$495 dgn MFE p50 0,6%; 81/105 mfe<1% (Σ-$341, 44x rugi hanya
0..-0,5% — drag kecil yang menumpuk). Sim cut flat saat bars>=2 & MFE<1%:
hemat ≈ +$280/30 hari. OOS split-waktu (mid 11/12): desain n=28 Σ-$212 /
blind n=53 Σ-$129 — tanda sama (keduanya rugi → cut menguntungkan dua sisi).

Instrumen forward: di jalur live K85 (~90s), saat posisi berumur >=2 bar 4h
DAN MFE live < fast_cut_mfe_pct (1%) → tulis 1 baris "hit" (dedupe per
posisi). Outcome final dilengkapi observe_close() saat SELL → A/B
counterfactual vs exit nyata. Kriteria promosi (kanon): hemat bersih
>= +$100/30 hari DAN maksimal 1 winner >= +5% yang terblokir.

Kontrak keselamatan (sama dgn shadow lain):
  * TIDAK mengubah keputusan trading — hanya append
    logs/regime_shadow_fastcut.jsonl.
  * Fail-open: semua error ditelan (return None / False).
  * Rollback: config.fast_cut_shadow_enabled=False + restart (1 flag).
"""
from __future__ import annotations

import json
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PATH = ROOT / "logs" / "regime_shadow_fastcut.jsonl"

# state in-memory: token16 -> True (hit sudah dicatat utk posisi ini)
_SEEN: dict = {}
_SEEN_MAX = 4096


def _f(x):
    try:
        v = float(x)
        return v if v == v else None  # tolak NaN
    except Exception:
        return None


def reset() -> None:
    """Reset dedupe state (dipakai test)."""
    _SEEN.clear()


def _append(row: dict) -> None:
    try:
        PATH.parent.mkdir(parents=True, exist_ok=True)
        with open(PATH, "a", encoding="utf-8") as f:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    except Exception:
        pass


def observe_tick(cfg, token16: str, symbol: str, regime: str,
                 live_px, entry_px, bars, trail_peak=None,
                 ts: float | None = None) -> bool:
    """Cek satu posisi; tulis 1 baris saat kondisi dead-entry terpicu.

    Kondisi (mirror K134-loop, ambang ketat): bars >= 2 DAN
    MFE_live < fast_cut_mfe_pct (default 1%). MFE_live dihitung dari
    trail_peak (peak K85) vs live_px saat ini — sama dgn definisi NOMFE live.
    Return True bila posisi tracked (hit/pernah), False selain itu.
    Aman: tak pernah raise.
    """
    try:
        if not getattr(cfg, "fast_cut_shadow_enabled", False):
            return False
        tok = (token16 or "")[:16]
        if not tok:
            return False
        if tok in _SEEN:
            return True  # sudah tracked (dedupe per posisi)
        px = _f(live_px)
        ep = _f(entry_px)
        if px is None or ep is None or px <= 0 or ep <= 0:
            return False
        nb = bars
        try:
            nb = int(nb) if nb is not None else None
        except Exception:
            nb = None
        if nb is None or nb < 2:
            return False
        # MFE live = (peak / ENTRY - 1) — mirror persis K134: peak K85 dibagi
        # entry (pos.price), BUKAN vs live_px. Peak fallback = entry.
        pk = _f(trail_peak) or ep
        if pk <= 0:
            return False
        mfe_now = (pk / ep - 1.0) * 100.0
        thr = float(getattr(cfg, "fast_cut_mfe_pct", 1.0))
        if mfe_now >= thr:
            return False
        _SEEN[tok] = True
        if len(_SEEN) > _SEEN_MAX:
            _SEEN.clear()
        _append({
            "ts": float(ts if ts is not None else time.time()),
            "iso": time.strftime("%d/%m %H:%M:%S", time.localtime(
                ts if ts is not None else time.time())),
            "event": "hit",
            "token16": tok, "symbol": symbol, "regime": regime,
            "live_px": px, "entry_px": ep, "peak_px": pk,
            "bars": nb, "mfe_now_pct": round(mfe_now, 2),
            "threshold_pct": thr,
        })
        return True
    except Exception:
        return False


def observe_close(cfg, token16: str, outcome_pct, usd=None,
                  exit_reason: str | None = None, mfe_pct=None,
                  ts: float | None = None) -> bool:
    """Pasangkan outcome SELL nyata dgn hit tercatat (baris 'close').

    Return True bila baris close ditulis (ada hit terbuka utk token ini).
    Aman: tak pernah raise.
    """
    try:
        tok = (token16 or "")[:16]
        if not tok or tok not in _SEEN:
            return False
        _SEEN.pop(tok, None)
        _append({
            "ts": float(ts if ts is not None else time.time()),
            "iso": time.strftime("%d/%m %H:%M:%S", time.localtime(
                ts if ts is not None else time.time())),
            "event": "close", "token16": tok,
            "outcome_pct": _f(outcome_pct), "usd": _f(usd),
            "exit_reason": exit_reason, "mfe_pct": _f(mfe_pct),
        })
        return True
    except Exception:
        return False
