# -*- coding: utf-8 -*-
"""shadow_be_stop.py — K193 (28/11): bayangan break-even stop lane D.

LOG-ONLY, NOL GATE (pola shadow_exit_overlay.py K169/K170 / shadow_floor_alt.py
K147/K192). Latar (kajian 28/11, jurnal 90 hari lane D_MIGRATED):
  * 25 posisi pernah MFE >= +15% lalu tutup MINUS (Σ -$2.942), termasuk 5 jatuh
    ke SL -20% penuh (-$1.236).
  * 61 posisi sejenis justru pulih exit plus — jadi BE-stop AGRESIF (exit saat
    mundur ke entry) berisiko memotong winner; yang diuji di sini CUMA
    menaikkan SL ke entry (break-even, TANPA exit) saat MFE >= ambang.
  * Replay historis HARAM (butuh path antara MFE dan exit -> look-ahead);
    satu-satunya bukti sah = catat "would-BE" FORWARD lalu pasangkan dgn
    outcome exit nyata.

Kontrak:
  * event "arm"  : pertama kali MFE >= BE_ARM_MFE_PCT pada posisi D live
    (dedupe per posisi; entry_px & waktu dicatat).
  * event "close": posisi tertutup — delta counterfactual:
      - bila outcome < 0: BE menyelamatkan (outcome - 0) = outcome itu sendiri.
      - bila outcome >= 0: BE tak mengubah apa pun (SL di entry tak tersentuh
        karena posisi tidak pernah turun ke entry... TIDAK DIKETAHUI dari data
        exit — jadi baris close menyimpan outcome utk dianalisis dgn bars).
    PENTING (batas kejujuran): tanpa path, delta beneran hanya bisa dihitung
    utk kasus exit minus (saved = |outcome|). Kasus plus = TIDAK TERBUKTI tak
    pernah menyentuh BE; dianalisis via n & med, bukan klaim per-kasus.
  * Fail-open: tak pernah raise. Rollback: cfg.shadow_be_stop_enabled=False
    + restart (1 flag).
"""
from __future__ import annotations

import json
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PATH = ROOT / "logs" / "regime_shadow_be_stop.jsonl"

BE_ARM_MFE_PCT = 15.0   # ambang arm: MFE pernah >= ini → SL hipotetis naik ke entry

# state in-memory: token16 -> dict(armed, entry_px, arm_ts, peak_px)
_SEEN: dict = {}
_SEEN_MAX = 4096


def _f(x):
    try:
        v = float(x)
        return v if v == v else None  # tolak NaN
    except Exception:
        return None


def reset() -> None:
    """Reset dedupe/state (dipakai test)."""
    _SEEN.clear()


def _write(row: dict) -> None:
    try:
        with open(PATH, "a", encoding="utf-8") as f:
            f.write(json.dumps(row, ensure_ascii=True) + "\n")
    except Exception:
        pass


def observe_tick(cfg, token16: str, symbol: str, regime: str,
                 live_px, entry_px, peak_px=None, mfe_pct=None,
                 bars=None, ts: float | None = None) -> dict | None:
    """Catat arm BE-stop hipotetis utk 1 posisi D pada 1 tick live.

    Return dict status (None bila tak relevan / sudah armed). Log-only.
    """
    try:
        if not getattr(cfg, "shadow_be_stop_enabled", False):
            return None
        if "D_MIGRATED" not in str(regime or ""):
            return None
        ep = _f(entry_px)
        if not ep or ep <= 0:
            return None
        tok = str(token16)
        rec = _SEEN.get(tok)
        if rec is None:
            if len(_SEEN) >= _SEEN_MAX:
                _SEEN.clear()
            rec = _SEEN[tok] = {"armed": False, "entry_px": ep,
                                "arm_ts": None, "peak_px": ep}
        pk = _f(peak_px)
        if pk and pk > rec.get("peak_px") or (pk and rec.get("peak_px") is None):
            rec["peak_px"] = max(pk, rec.get("peak_px") or pk)
        if rec.get("armed"):
            return None  # dedupe: arm sekali per posisi
        mf = _f(mfe_pct)
        # fallback: hitung MFE dari peak jika kolom tak tersedia
        if mf is None and pk:
            mf = (pk / ep - 1.0) * 100.0
        if mf is None or mf < BE_ARM_MFE_PCT:
            return None
        now = float(ts if ts is not None else time.time())
        rec["armed"] = True
        rec["arm_ts"] = now
        row = {
            "ts": round(now, 1),
            "iso": time.strftime("%d/%m %H:%M:%S", time.localtime(now)),
            "event": "arm",
            "token16": tok,
            "symbol": str(symbol or ""),
            "regime": str(regime or ""),
            "entry_px": ep,
            "live_px": _f(live_px),
            "peak_px": rec.get("peak_px"),
            "mfe_pct": round(mf, 1),
            "bars": _f(bars),
            "be_mfe_threshold": BE_ARM_MFE_PCT,
        }
        _write(row)
        return {"status": "arm"}
    except Exception:
        return None


def observe_close(cfg, token16: str, symbol: str, regime: str,
                  exit_reason: str = "", outcome_pct=None, usd=None,
                  mfe_pct=None, ts: float | None = None) -> bool:
    """Pasangkan outcome exit NYATA dgn arm BE yang pernah aktif.

    Baris close membawa: outcome nyata, dan saved_usd (hanya bila outcome<0:
    BE mengubah loss jadi ~0 → saved = |usd|). Kasus outcome>=0 TIDAK diberi
    klaim saved (tak diketahui apakah path pernah turun ke entry).
    Return True bila baris close ditulis. Aman: tak pernah raise.
    """
    try:
        if not getattr(cfg, "shadow_be_stop_enabled", False):
            return False
        tok = str(token16)
        rec = _SEEN.pop(tok, None)
        if not rec or not rec.get("armed"):
            return False
        now = float(ts if ts is not None else time.time())
        out = _f(outcome_pct)
        usd_v = _f(usd)
        saved = None
        if out is not None and out < 0 and usd_v is not None and usd_v < 0:
            saved = round(-usd_v, 2)  # loss yang (secara hipotetis) dihindari
        row = {
            "ts": round(now, 1),
            "iso": time.strftime("%d/%m %H:%M:%S", time.localtime(now)),
            "event": "close",
            "token16": tok,
            "symbol": str(symbol or ""),
            "regime": str(regime or ""),
            "exit_reason": str(exit_reason or "")[:80],
            "outcome_pct": out,
            "usd": usd_v,
            "mfe_pct": _f(mfe_pct),
            "entry_px": rec.get("entry_px"),
            "arm_ts": rec.get("arm_ts"),
            "saved_usd": saved,  # None = tak terukur (exit plus / data kosong)
        }
        _write(row)
        return True
    except Exception:
        return None


def report() -> dict:
    """Ringkasan state (utk alat laporan/manual)."""
    armed = sum(1 for r in _SEEN.values() if r.get("armed"))
    return {"tracked": len(_SEEN), "armed": armed}
