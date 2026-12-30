# -*- coding: utf-8 -*-
"""K257 tests — 3 fix hasil audit ChatGPT 30/12 (diverifikasi ke source).

1. Volume unit: live feed WAJIB h1 (konsisten dgn kalibrasi candle 1h),
   bukan h24 -> gate volume absolut & dead-detect berfungsi lagi.
2. GMGN fail-closed utk data KOTOR (dict ada tapi error / semua field
   kunci kosong) -> entry diblok; data hilang total (None) tetap fail-open.
3. net_realized_pnl: gross - biaya sisi jual (= delta capital) tersedia
   di summary; evaluasi wajib net.
"""
import pytest
import sys, os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from trenches.config import TrenchesConfig
from trenches.machine import PostPumpReclaimMachine, MarketSnapshot, MachineState
from trenches.paper import PaperExecutor, CostModel
from trenches.machine import Event, EventKind


# ──────────────────────────────────────────────
# Fix 1 — unit volume
# ──────────────────────────────────────────────

class TestK257VolumeUnit:
    def test_config_volume_window_is_h1(self):
        cfg = TrenchesConfig()
        assert cfg.volume_window == "h1"

    def test_gecko_pool_snapshot_uses_h1(self, monkeypatch):
        """GeckoTerminal pool snapshot harus ambil volume_usd.h1, bukan h24."""
        from trenches import data as data_mod

        def fake_http(url, headers=None):
            return {"data": {"attributes": {
                "base_token_price_usd": "0.5",
                "reserve_in_usd": "50000",
                "volume_usd": {"h24": "999999.0", "h1": "4200.0", "m5": "300.0"},
                "pool_created_at": "2026-12-30T00:00:00Z",
            }}}

        monkeypatch.setattr(data_mod, "_http_json", fake_http)
        cfg = TrenchesConfig()
        snap = data_mod.gecko_pool_snapshot(cfg, "POOL123", network="solana")
        assert snap.volume_usd == 4200.0  # h1, BUKAN h24 (999999)

    def test_gecko_trending_pools_uses_h1(self, monkeypatch):
        from trenches import data as data_mod

        def fake_http(url, headers=None):
            return {"data": [{"attributes": {
                "base_token_price_usd": "0.5",
                "reserve_in_usd": "50000",
                "volume_usd": {"h24": "888888.0", "h1": "1234.0"},
                "pool_created_at": "2026-12-30T00:00:00Z",
            }}]}

        monkeypatch.setattr(data_mod, "_http_json", fake_http)
        cfg = TrenchesConfig()
        snaps = data_mod.gecko_trending_pools(cfg, network="solana", limit=1)
        assert len(snaps) == 1
        assert snaps[0].volume_usd == 1234.0

    def test_min_volume_gate_uses_h1_semantics(self):
        """Dokumentasi unit: threshold 2000 = $2000/jam. Volume h1 di bawah
        threshold harus memblokir qualify (perilaku machine dengan unit benar)."""
        cfg = TrenchesConfig()
        m = PostPumpReclaimMachine("T", cfg)
        # volume h1 = 1500 < min_volume_usd 2000 -> TIDAK qualify
        m.step(MarketSnapshot(ts=1_700_000_000.0, price_usd=1.0,
                              volume_usd=1_500.0, liquidity_usd=50_000))
        assert m.state == MachineState.INIT
        # volume h1 = 3000 > 2000 -> qualify
        m.step(MarketSnapshot(ts=1_700_000_000.0 + 3600, price_usd=1.0,
                              volume_usd=3_000.0, liquidity_usd=50_000))
        assert m.state == MachineState.WATCHING


# ──────────────────────────────────────────────
# Fix 2 — GMGN fail-closed utk data kotor
# ──────────────────────────────────────────────

class _HealthySeries:
    """Pump -> retrace -> absorb (10 bar, default K257b) -> reclaim, siap entry."""

    def __init__(self):
        self.ts = 1_700_000_000.0

    def next(self, price: float, vol: float = 15_000, gmgn: dict | None = None) -> MarketSnapshot:
        self.ts += 300.0
        return MarketSnapshot(ts=self.ts, price_usd=price, volume_usd=vol,
                              liquidity_usd=50_000, gmgn_security=gmgn)

    def warmup(self, m: PostPumpReclaimMachine) -> None:
        for s in [
            self.next(1.00, 8_000), self.next(1.10, 9_000), self.next(1.40, 30_000),
            self.next(1.90, 35_000), self.next(2.10, 40_000), self.next(1.85, 25_000),
            self.next(1.60, 18_000), self.next(1.42, 12_000), self.next(1.36, 9_000),
            self.next(1.38, 5_000), self.next(1.37, 4_800), self.next(1.39, 4_500),
            self.next(1.38, 4_200), self.next(1.40, 4_000), self.next(1.41, 3_800),
            self.next(1.39, 3_600), self.next(1.40, 3_400), self.next(1.41, 3_300),
            self.next(1.39, 3_200),
            self.next(1.60, 10_000), self.next(1.62, 10_500), self.next(1.64, 11_000),
        ]:
            m.step(s)


class TestK257GmgnFailClosed:
    def test_error_dict_blocks_entry(self):
        """Key ada, query gagal (dict {'error': ...}) -> entry DIBLOK."""
        cfg = TrenchesConfig()
        m = PostPumpReclaimMachine("T", cfg)
        h = _HealthySeries()
        h.warmup(m)
        g = {"error": "fetch_failed: HTTP 429"}
        m.step(h.next(2.15, gmgn=g))
        m.step(h.next(2.18, gmgn=g))
        assert len(m._entries) == 0
        assert m.state != MachineState.ACTIVE

    def test_all_fields_none_blocks_entry(self):
        """Dict ada tapi semua field kunci kosong (respons rusak) -> DIBLOK."""
        cfg = TrenchesConfig()
        m = PostPumpReclaimMachine("T", cfg)
        h = _HealthySeries()
        h.warmup(m)
        g = {"is_honeypot": None, "rug_ratio": None, "sell_tax": None,
             "top10_holder_rate": None}
        m.step(h.next(2.15, gmgn=g))
        m.step(h.next(2.18, gmgn=g))
        assert len(m._entries) == 0

    def test_clean_data_still_passes(self):
        """Data bersih lengkap -> entry jalan (fail-closed tidak over-blok)."""
        cfg = TrenchesConfig()
        m = PostPumpReclaimMachine("T", cfg)
        h = _HealthySeries()
        h.warmup(m)
        g = {"is_honeypot": False, "rug_ratio": 0.05, "sell_tax": 0.0,
             "top10_holder_rate": 0.3, "renounced_mint": True, "renounced_freeze": True}
        m.step(h.next(2.15, gmgn=g))
        assert m.state == MachineState.ACTIVE
        assert len(m._entries) == 1

    def test_require_data_false_restores_fail_open(self):
        """Escape hatch: gmgn_require_data=False -> data kotor tidak memblok."""
        cfg = TrenchesConfig.from_settings(gmgn_require_data=False)
        m = PostPumpReclaimMachine("T", cfg)
        h = _HealthySeries()
        h.warmup(m)
        g = {"error": "fetch_failed: HTTP 429"}
        m.step(h.next(2.15, gmgn=g))
        assert m.state == MachineState.ACTIVE
        assert len(m._entries) == 1

    def test_none_still_fail_open(self):
        """Data hilang total (CLI off / no key) -> tetap fail-open (by design)."""
        cfg = TrenchesConfig()
        m = PostPumpReclaimMachine("T", cfg)
        h = _HealthySeries()
        h.warmup(m)
        m.step(h.next(2.15))
        assert m.state == MachineState.ACTIVE
        assert len(m._entries) == 1


# ──────────────────────────────────────────────
# Fix 3 — net realized PnL
# ──────────────────────────────────────────────

class TestK257NetPnl:
    def _roundtrip(self):
        cfg = TrenchesConfig()
        execr = PaperExecutor(cfg, CostModel(fee_bps=25, slippage_bps=150, gas_usd=0.02))
        execr.apply("T", Event(EventKind.BUY_TRANCHE, ts=1.0, price_usd=1.0,
                               tranche=1, close_frac=1.0, msg="entry"))
        execr.apply("T", Event(EventKind.SELL_TP, ts=2.0, price_usd=2.0,
                               close_frac=1.0, msg="tp"))
        return execr

    def test_net_less_than_gross(self):
        """Round-trip profit: net = gross - biaya sisi jual < gross."""
        execr = self._roundtrip()
        assert execr.total_fees_usd > 0
        assert execr.sell_fees_usd > 0
        assert execr.sell_fees_usd < execr.total_fees_usd  # fee buy tidak dobel hitung
        assert execr.net_realized_pnl == pytest.approx(
            execr.realized_pnl - execr.sell_fees_usd)
        assert execr.net_realized_pnl < execr.realized_pnl

    def test_summary_has_net_key(self):
        execr = self._roundtrip()
        s = execr.summary(price=1.0)
        assert "net_realized_pnl_usd" in s

    def test_net_matches_capital_delta(self):
        """Invariant inti: net PnL == delta capital utk posisi tertutup penuh
        (fee buy sudah di cost basis; fee jual mengurangi capital)."""
        cfg = TrenchesConfig()
        execr = PaperExecutor(cfg, CostModel(fee_bps=25, slippage_bps=150, gas_usd=0.02))
        start = execr.capital
        execr.apply("T", Event(EventKind.BUY_TRANCHE, ts=1.0, price_usd=1.0,
                               tranche=1, close_frac=1.0, msg="entry"))
        execr.apply("T", Event(EventKind.SELL_TP, ts=2.0, price_usd=2.0,
                               close_frac=1.0, msg="tp"))
        assert execr.capital - start == pytest.approx(execr.net_realized_pnl)

    def test_losing_roundtrip_net_more_negative_than_gross(self):
        """Round-trip rugi: biaya jual bikin net LEBIH BURUK dari gross."""
        cfg = TrenchesConfig()
        execr = PaperExecutor(cfg, CostModel(fee_bps=25, slippage_bps=150, gas_usd=0.02))
        execr.apply("T", Event(EventKind.BUY_TRANCHE, ts=1.0, price_usd=1.0,
                               tranche=1, close_frac=1.0, msg="entry"))
        execr.apply("T", Event(EventKind.SELL_SL, ts=2.0, price_usd=0.8,
                               close_frac=1.0, msg="sl"))
        assert execr.realized_pnl < 0
        assert execr.net_realized_pnl < execr.realized_pnl  # net lebih buruk
