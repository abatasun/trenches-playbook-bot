# -*- coding: utf-8 -*-
"""K251 test — gate B mid-cap RH (mcap >= $10jt diblok dari entry B_MOMENTUM).

Mirror K239 SOL (di sana $50jt). Bukti bedah jurnal RH 28/11-10/12
(tools/_k250_probe_b_mikro.py): band 10-50jt TRAIN PF 0.70 Σ-41, OOS PF 0.27
Σ-287 — bobor konsisten dua sub-periode; 5 token sama di-re-entry berulang,
kelima negative per-token. Band 1-10jt tetap hidup (TRAIN PF 2.25, OOS +13).
Rollback: cfg.b_mayor_entry_disabled=False + restart (pola K128/K239).
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from regime import engine
from regime.base import Event


def _ev(kind="BUY", regime="B_MOMENTUM", price=1.0):
    return Event(kind=kind, price=price, regime=regime, msg="t")


def test_k251_blocks_midcap_buy():
    """0xd0601ce mcap $19.5jt — BUY B band 10-50jt harus diblok."""
    out = engine._apply_b_mayor_gate(_ev(), mcap_usd=19_500_000.0, enabled=True)
    assert out.kind == "NOTE", out
    assert "mid-cap" in out.msg
    assert "SKIP entry" in out.msg


def test_k251_allows_mikro_buy():
    """Mikro $1,6jt — lolos (edge B ada di mikro: TRAIN PF 2.25)."""
    out = engine._apply_b_mayor_gate(_ev(), mcap_usd=1_603_258.0, enabled=True)
    assert out.kind == "BUY", out


def test_k251_boundary_10jt():
    """Tepat $10jt = diblok (>=), $9,99jt = lolos."""
    out_eq = engine._apply_b_mayor_gate(_ev(), mcap_usd=10_000_000.0, enabled=True)
    assert out_eq.kind == "NOTE"
    out_below = engine._apply_b_mayor_gate(_ev(), mcap_usd=9_999_999.0, enabled=True)
    assert out_below.kind == "BUY"


def test_k251_failopen_mcap_none():
    """mcap None = fail-open (data belum ada — K132/K23 yang memutuskan)."""
    out = engine._apply_b_mayor_gate(_ev(), mcap_usd=None, enabled=True)
    assert out.kind == "BUY", out


def test_k251_disabled_flag_lolos_semua():
    """Rollback: enabled=False -> tidak ada blok (pola K128)."""
    assert engine._apply_b_mayor_gate(_ev(), mcap_usd=500e6, enabled=False).kind == "BUY"


def test_k251_non_buy_tak_tersentuh():
    """SELL/NOTE/Regime lain tidak tersentuh gate."""
    assert engine._apply_b_mayor_gate(_ev(kind="SELL"), mcap_usd=500e6,
                                      enabled=True).kind == "SELL"
    assert engine._apply_b_mayor_gate(_ev(regime="C_POSTPUMP"), mcap_usd=500e6,
                                      enabled=True).kind == "BUY"


def test_k251_config_default_on():
    """Flag default ON + threshold $10jt (vonis prereg K250)."""
    from regime.config import RegimeConfig
    cfg = RegimeConfig()
    assert cfg.b_mayor_entry_disabled is True
    assert cfg.b_mayor_mcap_max_usd == 10_000_000.0
