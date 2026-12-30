# -*- coding: utf-8 -*-
"""K259 tests — GMGN gate engine RH fail-closed (mirror K257 ke sisi Robinhood).

Cakupan:
1. Data kotor (raw error / field kunci kosong) + CLI ON -> BUY jadi NOTE (block)
2. Layer off (CLI off) -> tetap fail-open (BUY lolos)
3. Data bersih -> lolos (tidak berubah)
4. Data kotor TIDAK masuk cache 24j (retry di BUY berikutnya)
5. Escape hatch GMGN_REQUIRE_DATA=0 -> fail-open penuh
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

import pytest
from regime import engine
from regime.base import Event
from trenches.gmgn import GmgnSecurity


def _buy():
    return Event(kind="BUY", price=0.1, regime="C_POSTPUMP")


class TestK259FailClosed:
    def test_dirty_data_blocks_when_cli_on(self, monkeypatch):
        sec = GmgnSecurity(raw={"error": "timeout"})
        monkeypatch.setattr(engine, "_gmgn_security_cached", lambda tf, chain="robinhood": sec)
        monkeypatch.setattr(engine, "_gmgn_is_available", lambda: True)
        out = engine._apply_gmgn_security_gate(_buy(), "0xabc", "0x" + "a" * 40)
        assert out.kind == "NOTE"
        assert "fail-closed" in out.msg

    def test_all_none_fields_block_when_cli_on(self, monkeypatch):
        sec = GmgnSecurity()  # semua field None = data kotor
        monkeypatch.setattr(engine, "_gmgn_security_cached", lambda tf, chain="robinhood": sec)
        monkeypatch.setattr(engine, "_gmgn_is_available", lambda: True)
        out = engine._apply_gmgn_security_gate(_buy(), "0xabc", "0x" + "a" * 40)
        assert out.kind == "NOTE"

    def test_layer_off_still_fail_open(self, monkeypatch):
        sec = GmgnSecurity(raw={"error": "cli missing"})
        monkeypatch.setattr(engine, "_gmgn_security_cached", lambda tf, chain="robinhood": sec)
        monkeypatch.setattr(engine, "_gmgn_is_available", lambda: False)
        out = engine._apply_gmgn_security_gate(_buy(), "0xabc", "0x" + "a" * 40)
        assert out.kind == "BUY"

    def test_escape_hatch_require_data_zero(self, monkeypatch):
        sec = GmgnSecurity(raw={"error": "timeout"})
        monkeypatch.setattr(engine, "_gmgn_security_cached", lambda tf, chain="robinhood": sec)
        monkeypatch.setattr(engine, "_gmgn_is_available", lambda: True)
        monkeypatch.setenv("GMGN_REQUIRE_DATA", "0")
        out = engine._apply_gmgn_security_gate(_buy(), "0xabc", "0x" + "a" * 40)
        assert out.kind == "BUY"

    def test_clean_data_passes(self, monkeypatch):
        sec = GmgnSecurity(is_honeypot=False, rug_ratio=0.05,
                           sell_tax=0.0, top10_holder_rate=0.3,
                           bundler_rate=0.1, raw={"address": "0xabc"})
        monkeypatch.setattr(engine, "_gmgn_security_cached", lambda tf, chain="robinhood": sec)
        monkeypatch.setattr(engine, "_gmgn_is_available", lambda: True)
        out = engine._apply_gmgn_security_gate(_buy(), "0xabc", "0x" + "a" * 40)
        assert out.kind == "BUY"

    def test_partial_clean_data_passes(self, monkeypatch):
        """Data sebagian terisi (honeypot False + rug 0) = bersih -> lolos."""
        sec = GmgnSecurity(is_honeypot=False, rug_ratio=0.0,
                           raw={"address": "0xabc"})
        monkeypatch.setattr(engine, "_gmgn_security_cached", lambda tf, chain="robinhood": sec)
        monkeypatch.setattr(engine, "_gmgn_is_available", lambda: True)
        out = engine._apply_gmgn_security_gate(_buy(), "0xabc", "0x" + "a" * 40)
        assert out.kind == "BUY"


class TestK259DirtyDetection:
    def test_dirty_via_raw_error(self):
        assert engine._gmgn_dirty(GmgnSecurity(raw={"error": "x"})) is True

    def test_dirty_via_all_none(self):
        assert engine._gmgn_dirty(GmgnSecurity()) is True

    def test_clean_with_partial_fields(self):
        assert engine._gmgn_dirty(GmgnSecurity(is_honeypot=False)) is False

    def test_renounced_not_counted_for_rh(self):
        """RH token: renounced_mint=False (artefak parser) tidak bikin 'dirty'."""
        sec = GmgnSecurity(is_honeypot=False, rug_ratio=0.1,
                           renounced_mint=False, raw={"address": "0x"})
        assert engine._gmgn_dirty(sec) is False


class TestK259NoDirtyCache:
    def test_dirty_not_cached(self, monkeypatch):
        engine._GMGN_CACHE.clear()
        calls = {"n": 0}

        def fake_gmgn(addr, chain="robinhood"):
            calls["n"] += 1
            return GmgnSecurity(raw={"error": "boom"})

        monkeypatch.setitem(sys.modules, "trenches.gmgn",
                            type("m", (), {"gmgn_security": staticmethod(fake_gmgn)}))
        s1 = engine._gmgn_security_cached("token1234567890abcdef")
        assert engine._GMGN_CACHE.get("token12345678") is None  # tidak masuk cache
        s2 = engine._gmgn_security_cached("token1234567890abcdef")
        assert calls["n"] == 2  # retry, bukan baca cache

    def test_clean_cached(self, monkeypatch):
        engine._GMGN_CACHE.clear()
        calls = {"n": 0}

        def fake_gmgn(addr, chain="robinhood"):
            calls["n"] += 1
            return GmgnSecurity(is_honeypot=False, rug_ratio=0.0,
                                raw={"address": addr})

        monkeypatch.setitem(sys.modules, "trenches.gmgn",
                            type("m", (), {"gmgn_security": staticmethod(fake_gmgn)}))
        engine._gmgn_security_cached("cleantoken12345678")
        engine._gmgn_security_cached("cleantoken12345678")
        assert calls["n"] == 1  # ke-2 dari cache
        engine._GMGN_CACHE.clear()
