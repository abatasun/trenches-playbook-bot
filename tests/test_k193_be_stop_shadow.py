# -*- coding: utf-8 -*-
"""[K193 28/11] Tes shadow BE-stop lane D (log-only).

Kasus:
1. Arm: MFE >= 15% → 1 baris "arm", dedupe (tick berikutnya tak menulis lagi).
2. MFE < 15% → tidak arm.
3. Bukan lane D → tidak arm.
4. Close setelah arm: outcome minus → saved_usd = |usd|; outcome plus →
   saved_usd None (tanpa klaim); state ter-pop (close kedua = False).
5. Flag mati → nol baris, nol state.
6. MFE None + peak cukup → MFE dihitung dari peak (fallback).
"""
import json
import sys
import time
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
if str(REPO / "src") not in sys.path:
    sys.path.insert(0, str(REPO / "src"))

from regime import shadow_be_stop as sbs
from regime.config import RegimeConfig


@pytest.fixture(autouse=True)
def _sandbox(tmp_path, monkeypatch):
    """Semua artefact ke tmp_path — nol tulis ke log produksi (pitfall K85)."""
    monkeypatch.setattr(sbs, "PATH", tmp_path / "be_stop.jsonl", raising=False)
    sbs.reset()
    yield
    sbs.reset()


def _cfg(**kw):
    return RegimeConfig(**kw)


def _read(path):
    if not Path(path).exists():
        return []
    return [json.loads(l) for l in Path(path).read_text(encoding="utf-8").splitlines() if l.strip()]


def test_arm_saat_mfe_ge_15_dan_dedupe():
    cfg = _cfg()
    r = sbs.observe_tick(cfg, "0xbeef01", "SYM", "D_MIGRATED",
                         0.001, 0.001, peak_px=0.0012, mfe_pct=20.0, ts=1_000_000.0)
    assert r and r["status"] == "arm"
    rows = _read(sbs.PATH)
    assert len(rows) == 1 and rows[0]["event"] == "arm"
    assert rows[0]["mfe_pct"] == 20.0
    # tick berikutnya — sudah armed → tak menulis lagi
    r2 = sbs.observe_tick(cfg, "0xbeef01", "SYM", "D_MIGRATED",
                          0.001, 0.001, peak_px=0.0013, mfe_pct=25.0, ts=1_000_100.0)
    assert r2 is None
    assert len(_read(sbs.PATH)) == 1


def test_mfe_di_bawah_ambang_tidak_arm():
    cfg = _cfg()
    r = sbs.observe_tick(cfg, "0xbeef02", "SYM", "D_MIGRATED",
                         0.001, 0.001, peak_px=0.0011, mfe_pct=10.0, ts=1_000_000.0)
    assert r is None
    assert _read(sbs.PATH) == []


def test_bukan_lane_d_tidak_arm():
    cfg = _cfg()
    r = sbs.observe_tick(cfg, "0xbeef03", "SYM", "B_MOMENTUM",
                         0.001, 0.001, peak_px=0.0015, mfe_pct=50.0, ts=1_000_000.0)
    assert r is None
    assert _read(sbs.PATH) == []


def test_close_minus_menyimpan_saved_plus_tanpa_klaim():
    cfg = _cfg()
    sbs.observe_tick(cfg, "0xbeef04", "SYM", "D_MIGRATED",
                     0.001, 0.001, peak_px=0.0013, mfe_pct=30.0, ts=1_000_000.0)
    ok = sbs.observe_close(cfg, "0xbeef04", "SYM", "D_MIGRATED",
                           exit_reason="K85 real-time SL",
                           outcome_pct=-20.0, usd=-200.0, mfe_pct=30.0)
    assert ok is True
    rows = _read(sbs.PATH)
    close = [r for r in rows if r["event"] == "close"][0]
    assert close["saved_usd"] == 200.0
    # state ter-pop: close kedua → False
    ok2 = sbs.observe_close(cfg, "0xbeef04", "SYM", "D_MIGRATED",
                            exit_reason="dup", outcome_pct=-5.0, usd=-50.0)
    assert ok2 is False

    # kasus exit plus: arm lalu close positif → saved None
    sbs.observe_tick(cfg, "0xbeef05", "SYM", "D_MIGRATED",
                     0.001, 0.001, peak_px=0.0013, mfe_pct=30.0, ts=1_000_000.0)
    ok3 = sbs.observe_close(cfg, "0xbeef05", "SYM", "D_MIGRATED",
                            exit_reason="trailing", outcome_pct=12.0, usd=120.0)
    assert ok3 is True
    close5 = [r for r in _read(sbs.PATH) if r["event"] == "close" and r["token16"] == "0xbeef05"][0]
    assert close5["saved_usd"] is None


def test_flag_mati_nol_baris():
    import dataclasses
    cfg = dataclasses.replace(_cfg(), shadow_be_stop_enabled=False)
    r = sbs.observe_tick(cfg, "0xbeef06", "SYM", "D_MIGRATED",
                         0.001, 0.001, peak_px=0.0013, mfe_pct=30.0)
    assert r is None
    ok = sbs.observe_close(cfg, "0xbeef06", "SYM", "D_MIGRATED",
                           exit_reason="x", outcome_pct=-5.0, usd=-50.0)
    assert ok is False
    assert _read(sbs.PATH) == []


def test_fallback_mfe_dari_peak():
    cfg = _cfg()
    # mfe_pct None, peak 26% di atas entry → arm (fallback)
    r = sbs.observe_tick(cfg, "0xbeef07", "SYM", "D_MIGRATED",
                         0.001, 0.001, peak_px=0.00126, mfe_pct=None, ts=1_000_000.0)
    assert r and r["status"] == "arm"
