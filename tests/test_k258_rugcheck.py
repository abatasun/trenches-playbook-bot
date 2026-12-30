# -*- coding: utf-8 -*-
"""K258 tests — Rugcheck security layer kedua (api.rugcheck.xyz, keyless).

Cakupan:
1. Parser adapter (payload nyata BONK-like -> field benar)
2. Gate machine _rugcheck_blocked (fail-closed, warn lolos, danger block,
   authority block, transfer-fee block, off-switch)
3. Gate terintegrasi dgn entry flow (healthy + rugcheck bersih = entry;
   healthy + danger = block)
"""
from __future__ import annotations

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

import pytest

from trenches.config import TrenchesConfig
from trenches.machine import PostPumpReclaimMachine, MachineState, MarketSnapshot
from trenches.rugcheck import parse_report

TS = [1_700_000_000.0]


def mk(price: float, vol: float, liq: float = 50_000, **kw) -> MarketSnapshot:
    s = MarketSnapshot(ts=TS[0], price_usd=price, volume_usd=vol, liquidity_usd=liq, **kw)
    TS[0] += 300.0
    return s


class TestRugcheckParser:
    def test_parse_bonk_like(self):
        """Payload ala BONK: authority None, 1 warn, fee 0."""
        payload = {
            "score_normalised": 7,
            "lpLockedPct": 37.36,
            "mintAuthority": None,
            "freezeAuthority": None,
            "transferFee": {"pct": 0, "maxAmount": 0},
            "risks": [{"name": "Mutable metadata", "level": "warn", "score": 100}],
        }
        r = parse_report(payload)
        d = r.to_gate_dict()
        assert d["score_normalised"] == 7.0
        assert d["lp_locked_pct"] == 37.36
        assert d["mint_authority"] is None
        assert d["transfer_fee_pct"] == 0.0
        assert d["risk_levels"] == ["warn"]

    def test_parse_transfer_fee_float(self):
        r = parse_report({"transferFee": {"pct": 5.5}, "risks": []})
        assert r.transfer_fee_pct == 5.5

    def test_parse_garbage_safe(self):
        r = parse_report({"transferFee": "x", "lpLockedPct": "y", "risks": "z"})
        assert r.transfer_fee_pct is None
        assert r.lp_locked_pct is None
        assert r.risk_levels == []


class TestRugcheckGate:
    def _healthy(self):
        return [
            mk(1.00, 8_000), mk(1.10, 9_000), mk(1.40, 30_000), mk(1.90, 35_000), mk(2.10, 40_000),
            mk(1.85, 25_000), mk(1.60, 18_000), mk(1.42, 12_000), mk(1.36, 9_000),
            mk(1.38, 5_000), mk(1.37, 4_800), mk(1.39, 4_500), mk(1.38, 4_200), mk(1.40, 4_000),
            mk(1.41, 3_800), mk(1.39, 3_600), mk(1.40, 3_400), mk(1.41, 3_300), mk(1.39, 3_200),
            mk(1.60, 10_000), mk(1.62, 10_500), mk(1.64, 11_000),
        ]

    def _entry_snap(self, m, **kw):
        last_ts = m._snapshots[-1].ts
        return MarketSnapshot(ts=last_ts + 300, price_usd=2.15, volume_usd=15_000,
                              liquidity_usd=50_000, **kw)

    def test_none_not_blocked(self):
        """rugcheck None -> layer nonaktif -> entry jalan."""
        cfg = TrenchesConfig.from_settings(absorb_bars=10, min_checklist_score=2)
        m = PostPumpReclaimMachine("T", cfg)
        for s in self._healthy():
            m.step(s)
        m.step(self._entry_snap(m))  # rugcheck default None
        assert m.state == MachineState.ACTIVE

    def test_clean_data_passes(self):
        cfg = TrenchesConfig.from_settings(absorb_bars=10, min_checklist_score=2)
        m = PostPumpReclaimMachine("T", cfg)
        for s in self._healthy():
            m.step(s)
        clean = {"score_normalised": 7.0, "lp_locked_pct": 37.0, "mint_authority": None,
                 "freeze_authority": None, "transfer_fee_pct": 0.0, "risk_levels": ["warn"]}
        m.step(self._entry_snap(m, rugcheck=clean))
        assert m.state == MachineState.ACTIVE
        assert len(m._entries) == 1

    def test_error_dict_blocks(self):
        """HTTP gagal -> {'error': ...} -> fail-closed block."""
        cfg = TrenchesConfig.from_settings(absorb_bars=10, min_checklist_score=2)
        m = PostPumpReclaimMachine("T", cfg)
        for s in self._healthy():
            m.step(s)
        m.step(self._entry_snap(m, rugcheck={"error": "rugcheck_fetch_failed"}))
        assert len(m._entries) == 0
        assert any("rugcheck=True" in t for t in m.metrics.transitions)

    def test_all_none_blocks(self):
        cfg = TrenchesConfig.from_settings(absorb_bars=10, min_checklist_score=2)
        m = PostPumpReclaimMachine("T", cfg)
        for s in self._healthy():
            m.step(s)
        m.step(self._entry_snap(m, rugcheck={"score_normalised": None, "risk_levels": []}))
        assert len(m._entries) == 0

    def test_require_data_false_restores_fail_open(self):
        cfg = TrenchesConfig.from_settings(absorb_bars=10, min_checklist_score=2,
                                           rugcheck_require_data=False)
        m = PostPumpReclaimMachine("T", cfg)
        for s in self._healthy():
            m.step(s)
        m.step(self._entry_snap(m, rugcheck={"error": "x"}))
        assert m.state == MachineState.ACTIVE

    def test_danger_level_blocks(self):
        cfg = TrenchesConfig.from_settings(absorb_bars=10, min_checklist_score=2)
        m = PostPumpReclaimMachine("T", cfg)
        for s in self._healthy():
            m.step(s)
        dirty = {"score_normalised": 50.0, "mint_authority": None, "freeze_authority": None,
                 "transfer_fee_pct": 0.0, "lp_locked_pct": 30.0, "risk_levels": ["danger"]}
        m.step(self._entry_snap(m, rugcheck=dirty))
        assert len(m._entries) == 0
        assert any("rugcheck=True" in t for t in m.metrics.transitions)

    def test_active_mint_authority_blocks(self):
        cfg = TrenchesConfig.from_settings(absorb_bars=10, min_checklist_score=2)
        m = PostPumpReclaimMachine("T", cfg)
        for s in self._healthy():
            m.step(s)
        dirty = {"score_normalised": 5.0, "mint_authority": "Auth111", "freeze_authority": None,
                 "transfer_fee_pct": 0.0, "risk_levels": []}
        m.step(self._entry_snap(m, rugcheck=dirty))
        assert len(m._entries) == 0

    def test_active_freeze_authority_blocks(self):
        cfg = TrenchesConfig.from_settings(absorb_bars=10, min_checklist_score=2)
        m = PostPumpReclaimMachine("T", cfg)
        for s in self._healthy():
            m.step(s)
        dirty = {"score_normalised": 5.0, "mint_authority": None, "freeze_authority": "Frz111",
                 "transfer_fee_pct": 0.0, "risk_levels": []}
        m.step(self._entry_snap(m, rugcheck=dirty))
        assert len(m._entries) == 0

    def test_high_transfer_fee_blocks(self):
        cfg = TrenchesConfig.from_settings(absorb_bars=10, min_checklist_score=2)
        m = PostPumpReclaimMachine("T", cfg)
        for s in self._healthy():
            m.step(s)
        dirty = {"score_normalised": 5.0, "mint_authority": None, "freeze_authority": None,
                 "transfer_fee_pct": 25.0, "risk_levels": []}
        m.step(self._entry_snap(m, rugcheck=dirty))
        assert len(m._entries) == 0

    def test_high_score_blocks(self):
        cfg = TrenchesConfig.from_settings(absorb_bars=10, min_checklist_score=2,
                                           rugcheck_max_score=100.0)
        m = PostPumpReclaimMachine("T", cfg)
        for s in self._healthy():
            m.step(s)
        dirty = {"score_normalised": 150.0, "mint_authority": None, "freeze_authority": None,
                 "transfer_fee_pct": 0.0, "risk_levels": []}
        m.step(self._entry_snap(m, rugcheck=dirty))
        assert len(m._entries) == 0

    def test_lp_lock_gate_respects_zero_off(self):
        """min_lp_locked=0 (default) -> lp 0% TIDAK diblok (gate off)."""
        cfg = TrenchesConfig.from_settings(absorb_bars=10, min_checklist_score=2)
        m = PostPumpReclaimMachine("T", cfg)
        for s in self._healthy():
            m.step(s)
        ok = {"score_normalised": 5.0, "mint_authority": None, "freeze_authority": None,
              "transfer_fee_pct": 0.0, "lp_locked_pct": 0.0, "risk_levels": []}
        m.step(self._entry_snap(m, rugcheck=ok))
        assert m.state == MachineState.ACTIVE
