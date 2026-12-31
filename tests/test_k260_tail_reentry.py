# -*- coding: utf-8 -*-
"""K260 test — guard re-entry ekor lintas-regime (<= -50% dalam 72j).

OOS split-waktu 31/12 (oos_cooldown_tail_rh.py, desain 31/08-01/12 / buta
01/12-30/12): set-terblokir design 7 SELL Σ-$354 (1 WIN +$48), blind 1 SELL
-$80 (0 WIN) — kedua sisi menguntungkan, korelasi +0,839. Cakupan overlap
K11 = 0/7 (korban semua lane C_POSTPUMP, gap 0,7-11,5j). Kanonis korban
JINQIAN -51,4% → re-entry 1,5j → -35,9%.
Rollback: reentry_tail_guard=False + restart (1 flag).
"""
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from regime import engine
from regime.base import Event
from regime.config import RegimeConfig


def _ev(kind="BUY", regime="C_POSTPUMP", price=1.0):
    return Event(kind=kind, price=price, regime=regime, msg="t")


def _rec(tok, pct, age_h):
    engine._record_exit_for_cooldown(tok, pct, ts=time.time() - age_h * 3600)


def setup_function(fn):
    engine._C_RECENT_RUNS.clear()
    engine._RECENT_EXITS.clear()


def test_k260_blocks_tail_recent():
    _rec("tok260", -51.4, 1.5)
    out = engine._apply_tail_reentry_gate(_ev("BUY", "C_POSTPUMP"), "tok260")
    assert out.kind == "NOTE", out
    assert "K260" in out.msg and "-50%" in out.msg


def test_k260_toleransi_batas_persis():
    _rec("tok260b", -50.0, 71.9)  # tepat -50%, tepat di bawah 72j → blok
    out = engine._apply_tail_reentry_gate(_ev("BUY", "B_MOMENTUM"), "tok260b")
    assert out.kind == "NOTE", out


def test_k260_cooldown_kedaluwarsa_lolos():
    _rec("tok260c", -60.0, 72.5)
    out = engine._apply_tail_reentry_gate(_ev("BUY", "C_POSTPUMP"), "tok260c")
    assert out.kind == "BUY", out


def test_k260_exit_di_atas_ambang_lolos():
    _rec("tok260d", -49.9, 1.0)
    out = engine._apply_tail_reentry_gate(_ev("BUY", "C_POSTPUMP"), "tok260d")
    assert out.kind == "BUY", out


def test_k260_exit_profit_lolos():
    _rec("tok260e", +20.0, 0.5)
    out = engine._apply_tail_reentry_gate(_ev("BUY", "D_MIGRATED"), "tok260e")
    assert out.kind == "BUY", out


def test_k260_tanpa_riwayat_lolos():
    out = engine._apply_tail_reentry_gate(_ev("BUY", "C_POSTPUMP"), "tok260f")
    assert out.kind == "BUY", out


def test_k260_lintas_regime():
    """K260 domain SEMUA regime (K11 hanya D)."""
    for reg in ("C_POSTPUMP", "B_MOMENTUM", "D_MIGRATED"):
        _rec(f"tok260g_{reg[:3]}", -55.0, 2.0)
        out = engine._apply_tail_reentry_gate(
            _ev("BUY", reg), f"tok260g_{reg[:3]}")
        assert out.kind == "NOTE", (reg, out)


def test_k260_non_buy_lolos():
    _rec("tok260h", -70.0, 1.0)
    out = engine._apply_tail_reentry_gate(_ev("SELL", "C_POSTPUMP"), "tok260h")
    assert out.kind == "SELL", out


def test_k260_flag_default_on():
    cfg = RegimeConfig()
    assert getattr(cfg, "reentry_tail_guard", False) is True


def test_k260_event_tetap_tercatat_via_record_exit():
    """Guard hanya membaca _RECENT_EXITS — tracker diisi oleh jalur SELL."""
    _rec("tok260i", -80.0, 0.2)
    assert "tok260i" in engine._RECENT_EXITS
    out = engine._apply_tail_reentry_gate(_ev("BUY", "C_POSTPUMP"), "tok260i")
    assert out.kind == "NOTE", out
