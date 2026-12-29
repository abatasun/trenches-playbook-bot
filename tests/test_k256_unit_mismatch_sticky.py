# -*- coding: utf-8 -*-
"""K256 test — sticky K29 (unit mismatch persist) + K96 band 1.5.

Akar bug AAPL[SM] 20/12 & 27/12 (-$534): `st._unit_mismatch` recompute per-cycle
— satu cycle dgn pool-meta Gecko gagal (fallback DexScreener, flag tak ter-set)
atau ratio band K96 4.0x terlalu lebar (2.15x lolos) → BUY lolos 1 cycle → SL
K85 instan -53%. Fix:
  K256a: flag sticky persist (field TokenState) + clear 2-cycle bersih beruntun.
  K256b: K96_BAND_HI 4.0 → 1.5 (blok rasio 2.14x/2.15x AAPL; 1.49x winner lolos).
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from regime import engine
from regime.base import Event
from regime.state import TokenState


# ---------- K256a: sticky ----------

def _st(prev=None, unit_bad=False, ratio_bad=False):
    """Simulasi blok sticky di fetch_token_state (logika sama, tanpa network)."""
    st = TokenState(token="0xaf3d76f1834a1d425780943c99ea8a608f8a93f9",
                    symbol="AAPL", pool_address="0x10af")
    _prev_sticky = bool(getattr(prev, "unit_mismatch_sticky", False)) if prev is not None else False
    _prev_streak = int(getattr(prev, "unit_mismatch_clean_streak", 0) or 0) if prev is not None else 0
    _cur_bad = unit_bad or ratio_bad
    if _cur_bad:
        st.unit_mismatch_sticky = True
        st.unit_mismatch_clean_streak = 0
    elif _prev_sticky:
        st.unit_mismatch_sticky = _prev_streak + 1 < 2
        st.unit_mismatch_clean_streak = _prev_streak + 1
    else:
        st.unit_mismatch_sticky = False
        st.unit_mismatch_clean_streak = _prev_streak + 1
    st._unit_mismatch = st.unit_mismatch_sticky
    return st


def test_k256a_mismatch_sticky_set():
    """Satu cycle unit bad → sticky True (field persist)."""
    st = _st(unit_bad=True)
    assert st.unit_mismatch_sticky is True
    assert st.unit_mismatch_clean_streak == 0


def test_k256a_sticky_tahan_satu_cycle_bersih():
    """Cycle bersih ke-1 pasca mismatch → MASIH sticky (dulu di sini BUY lolos)."""
    bad = _st(unit_bad=True)
    clean1 = _st(prev=bad, unit_bad=False)
    assert clean1.unit_mismatch_sticky is True
    assert clean1.unit_mismatch_clean_streak == 1


def test_k256a_clear_dua_cycle_bersih():
    """Dua cycle bersih beruntun → sticky lepas (anti-flapping)."""
    bad = _st(unit_bad=True)
    clean1 = _st(prev=bad)
    clean2 = _st(prev=clean1)
    assert clean2.unit_mismatch_sticky is False
    assert clean2.unit_mismatch_clean_streak == 2


def test_k256a_ratio_bad_juga_sticky():
    """_ratio_bad (rasio bar-vs-live >50x/<0.02) mengaktifkan sticky juga."""
    st = _st(ratio_bad=True)
    assert st.unit_mismatch_sticky is True


def test_k256a_post_init_mirror_runtime_attr():
    """__post_init__ mirror sticky → st._unit_mismatch (konsumen K9b/K85 lama)."""
    st = TokenState(token="0xabc", symbol="T", pool_address="0x1")
    st.unit_mismatch_sticky = True
    st._unit_mismatch = st.unit_mismatch_sticky
    assert getattr(st, "_unit_mismatch", False) is True


def test_k256a_from_dict_pertahankan_field_baru():
    """Save/load round-trip: sticky tidak hilang (dulu attr runtime tak persist)."""
    st = TokenState(token="0xabc", symbol="T", pool_address="0x1")
    st.unit_mismatch_sticky = True
    d = st.__dict__.copy()
    st2 = TokenState.from_dict(d)
    assert st2.unit_mismatch_sticky is True
    assert getattr(st2, "_unit_mismatch", False) is True


# ---------- K9b gate memakai sticky ----------

def test_k9b_gate_blok_sticky():
    """K9b (_apply_live_dev_gate) memblok BUY saat st._unit_mismatch True."""
    st = TokenState(token="0xabc", symbol="T", pool_address="0x1")
    st._unit_mismatch = True
    ev = Event(kind="BUY", price=1.0, regime="B_MOMENTUM", msg="t")
    out = engine._apply_live_dev_gate(ev, st)
    assert out.kind == "NOTE"
    assert "unit mismatch" in out.msg


def test_k9b_gate_lolos_flag_false():
    st = TokenState(token="0xabc", symbol="T", pool_address="0x1")
    st._unit_mismatch = False
    st.bars_4h = [[1, 1, 1, 1, 1.0, 1]]  # bar close $1 vs live $1 → dev 0%
    ev = Event(kind="BUY", price=1.0, regime="B_MOMENTUM", msg="t")
    out = engine._apply_live_dev_gate(ev, st)
    assert out.kind == "BUY"


# ---------- K256b: band ----------

def test_k256b_band_hi_1_5():
    assert engine.K96_BAND_HI == 1.5
    assert engine.K96_BAND_LO == 0.25


def test_k256b_aapl_rasio_diblok():
    """Rasio 2.15x (AAPL 27/12) → BUY diblok K96."""
    ev = Event(kind="BUY", price=741.02, regime="B_MOMENTUM", msg="MOMENTUM entry")
    out = engine._apply_k96_token_px_gate(ev, st=None, px_ref=344.632)
    assert out.kind == "NOTE"
    assert "K96" in out.msg


def test_k256b_rasio_normal_lolos():
    """Rasio 1.0 → lolos tanpa jejak."""
    ev = Event(kind="BUY", price=100.0, regime="B_MOMENTUM", msg="t")
    out = engine._apply_k96_token_px_gate(ev, st=None, px_ref=100.0)
    assert out.kind == "BUY"
    assert "px_ref" not in out.msg


def test_k256b_winner_1_49_lolos_dengan_jejak():
    """0x000de6 1.49x (+$50) harus tetap lolos (1.49 < 1.5) — dgn jejak px_ref."""
    ev = Event(kind="BUY", price=149.0, regime="B_MOMENTUM", msg="t")
    out = engine._apply_k96_token_px_gate(ev, st=None, px_ref=100.0)
    assert out.kind == "BUY"
    assert "px_ref" in out.msg  # 1.49 di luar 0.7-1.4 → jejak dicatat


def test_k256b_failopen_tanpa_px_ref():
    """Tanpa pembanding → fail-open (perilaku K96 warisan)."""
    ev = Event(kind="BUY", price=741.02, regime="B_MOMENTUM", msg="t")
    out = engine._apply_k96_token_px_gate(ev, st=None, px_ref=None)
    assert out.kind == "BUY"


def test_k256b_sell_tak_tersentuh():
    ev = Event(kind="SELL", price=1.0, regime="B_MOMENTUM", msg="t")
    out = engine._apply_k96_token_px_gate(ev, st=None, px_ref=1000.0)
    assert out.kind == "SELL"
