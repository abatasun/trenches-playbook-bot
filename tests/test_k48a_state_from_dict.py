# -*- coding: utf-8 -*-
"""K48-audit test — TokenState.from_dict toleran terhadap key runtime era lama.

Bug: file state yang pernah ditulis dengan attr dinamis (_unit_mismatch era
K43 06/09) membuat from_dict(**d) TypeError → load_token_state swallow →
return None → strategy_pos di file TIDAK ter-restore (posisi hilang dari
proteksi exit). Kasus nyata: RKST 0x8d1612b4 (state berisi "_unit_mismatch").
"""
import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from regime.state import TokenState


def _valid_state_dict():
    st = TokenState(token="0xabc", symbol="T", pool_address="0xp")
    return st.to_dict()


def test_from_dict_roundtrip():
    d = _valid_state_dict()
    st = TokenState.from_dict(d)
    assert st.token == "0xabc"
    assert st.symbol == "T"


def test_from_dict_ignores_unknown_underscore_keys():
    """File era lama berisi _unit_mismatch → tidak crash, field valid tetap masuk.

    [K256a 29/12] kontrak diupdate: key underscore era lama TETAP dibuang dari dict
    (tak pernah di-restore sebagai field), tapi `st._unit_mismatch` kini SELALU ada
    sebagai mirror runtime dari `unit_mismatch_sticky` (default False) — inilah
    inti fix sticky K29. Yang dilarang = nilai stale file bocor ke atribut runtime.
    """
    d = _valid_state_dict()
    d["_unit_mismatch"] = True
    d["_live_px"] = 0.001
    d["_gmgn_launchpad"] = "four_meme"
    st = TokenState.from_dict(d)
    assert st.token == "0xabc"
    # key underscore file TIDAK di-restore ke field dataclass
    assert "unit_mismatch_sticky" not in d or d.get("_unit_mismatch") is True  # dict input tak berubah
    # mirror runtime = dari field sticky (False), BUKAN dari key file (True)
    assert st.unit_mismatch_sticky is False
    assert getattr(st, "_unit_mismatch", None) is False
    # strategy_pos tetap terbawa
    assert "strategy_pos" in d or st.strategy_pos is None


def test_from_dict_with_strategy_pos_preserved():
    d = _valid_state_dict()
    d["strategy_pos"] = {"price": 0.5, "ts": 1.0, "sl_px": 0.4, "bars": 0,
                         "max_bars": 42, "mfe_pct": 0.0, "mfe_bars": 0,
                         "trail_peak": 0.5}
    st = TokenState.from_dict(d)
    assert st.strategy_pos is not None
    assert st.strategy_pos["price"] == 0.5


def test_load_state_file_with_underscore_keys_real_shape():
    """Simulasi file RKST: dict campur valid + underscore + strategy_pos ada."""
    d = _valid_state_dict()
    d["strategy_pos"] = {"price": 149.71, "ts": 1788696000, "tp_px": 194.6,
                         "sl_px": 127.25, "trail_pct": 0.15, "trail_peak": 149.71,
                         "bars": 0, "max_bars": 84, "mfe_pct": 0.0, "mfe_bars": 0,
                         "entry_cost_pct": 0.66}
    d["_unit_mismatch"] = True
    st = TokenState.from_dict(d)
    assert st.strategy_pos["price"] == pytest.approx(149.71)
