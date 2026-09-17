# -*- coding: utf-8 -*-
"""K81 regression tests — global re-entry cooldown (semua regime)."""
import pytest
import sys, os
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from regime import engine
from regime.engine import _apply_global_reentry_gate, _record_exit_for_cooldown
from regime.base import Event


def _buy(regime="C_POSTPUMP", price=0.1):
    return Event(kind="BUY", price=price, regime=regime)


class TestK81GlobalReentry:
    def test_no_exit_history_passes(self):
        ev = _buy()
        out = _apply_global_reentry_gate(ev, "0xabc")
        assert out.kind == "BUY"

    def test_recent_exit_profit_blocks(self):
        """K81: exit PROFIT pun diblok (berbeda dgn K11 yang hanya minus)."""
        _record_exit_for_cooldown("0xabc", 35.0, ts=time.time() - 600)  # 10m lalu
        out = _apply_global_reentry_gate(_buy(), "0xabc")
        assert out.kind == "NOTE"
        assert "K81" in out.msg

    def test_recent_exit_loss_blocks(self):
        _record_exit_for_cooldown("0xabc", -15.0, ts=time.time() - 600)
        out = _apply_global_reentry_gate(_buy(), "0xabc")
        assert out.kind == "NOTE"

    def test_old_exit_passes(self):
        """Exit > 24 jam → boleh entry lagi."""
        _record_exit_for_cooldown("0xabc", -15.0, ts=time.time() - 25 * 3600)
        out = _apply_global_reentry_gate(_buy(), "0xabc")
        assert out.kind == "BUY"

    def test_sell_event_untouched(self):
        """Gate hanya utk BUY — SELL/NOTE lewat tanpa cek."""
        sell = Event(kind="SELL", price=0.1, regime="C_POSTPUMP")
        _record_exit_for_cooldown("0xabc", -15.0, ts=time.time())
        assert _apply_global_reentry_gate(sell, "0xabc").kind == "SELL"

    def test_different_token_passes(self):
        """Token lain tidak kena cooldown token ini."""
        _record_exit_for_cooldown("0xabc", -15.0, ts=time.time())
        out = _apply_global_reentry_gate(_buy(), "0xdifferenttoken")
        assert out.kind == "BUY"

    def test_all_regimes_covered(self):
        """K81 mencakup SEMUA regime (B_MOMENTUM, C_POSTPUMP, D_MIGRATED, DEAD)."""
        _record_exit_for_cooldown("0xabc", 10.0, ts=time.time() - 600)
        for regime in ("B_MOMENTUM", "C_POSTPUMP", "D_MIGRATED", "DEAD"):
            out = _apply_global_reentry_gate(_buy(regime=regime), "0xabc")
            assert out.kind == "NOTE", f"regime {regime} tidak ter-blok"
