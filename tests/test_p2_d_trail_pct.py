# -*- coding: utf-8 -*-
"""[P2 09/10] D_MIGRATED trailing 20% -> 15%: cek nilai config + perilaku exit nyata.

Bukti A/B (tools/trail_ab_replay.py, path sama, OOS): D_MIGRATED Sep p=0,008 (n=7) /
Okt p=0,029 (n=23) — 15% lebih baik dari 20% di kedua window.
"""
from __future__ import annotations

import sys
from dataclasses import replace
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from regime.config import RegimeConfig          # noqa: E402
from regime.state import Bar4H                   # noqa: E402
from regime.strategies_bd import MigratedStrategy  # noqa: E402

T0 = 1_800_000_000.0
H = 14400.0


def bar(i, o, h, l, c):
    return Bar4H(ts=T0 + i * H, open=o, high=h, low=l, close=c, volume=100.0)


def path_retrace_16pct():
    """anchor migrasi -> demand 3 bar -> BUY @1.00 -> peak 1.35 -> retrace 17% (close 1.12)."""
    return [
        bar(0, 1.00, 1.02, 0.99, 1.00),
        bar(1, 1.00, 1.02, 0.99, 1.00),
        bar(2, 1.00, 1.02, 0.99, 1.00),
        bar(3, 1.00, 1.02, 0.99, 1.00),   # BUY @1.00 (demand_hold=3)
        bar(4, 1.00, 1.35, 0.99, 1.34),   # peak 1.35 (TP +40% = 1.40 belum kena)
        bar(5, 1.34, 1.34, 1.10, 1.12),   # lvl 15% = 1.1475 -> kena; lvl 20% = 1.08 -> tidak
    ]


def run(cfg):
    s = MigratedStrategy(cfg, "0x" + "ab" * 8, "AAA", 1000.0)
    evs = [e for e in (s.on_bar(b) for b in path_retrace_16pct()) if e]
    return evs, [e for e in evs if e.kind == "BUY"], [e for e in evs if e.kind == "SELL"]


def test_config_d_trail_15():
    assert RegimeConfig().d_trail_pct == 15.0


def test_trail15_exit_pada_retrace_17pct():
    _, buys, sells = run(RegimeConfig())
    assert len(buys) == 1 and buys[0].regime == "D_MIGRATED", buys
    assert len(sells) == 1, sells
    assert "trailing 15% dari peak" in sells[0].msg, sells[0].msg
    assert abs(sells[0].price - 1.12) < 1e-9, sells[0].price


def test_trail20_tidak_kena_pada_path_yang_sama():
    """Diskriminator: config lama (20%) TIDAK exit di path ini -> 15% memang mengubah perilaku."""
    _, buys, sells = run(replace(RegimeConfig(), d_trail_pct=20.0))
    assert len(buys) == 1 and sells == [], (buys, sells)
