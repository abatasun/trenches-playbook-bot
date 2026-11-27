# -*- coding: utf-8 -*-
"""[K192 28/11] Tes persist TRACK + reconcile shadow-floor-alt.

Kasus:
1. TRACK persist: kandidat baru tersimpan ke file; module re-import (simulasi
   restart) → TRACK terisi lagi dari disk.
2. Reconcile: kandidat lama tanpa verdict (simulasi korban restart) direkonstruksi
   dari bars_4h state, rule sama (WIN/DEAD/FLAT fixed-forward), baris VERDICT
   ditandai reconciled=True, tak ada dobel.
3. Reconcile tidak menyentuh kandidat yang window 48j belum selesai.
4. Reconcile fail-open bila state hilang (tidak raise, verdict tetap kosong).
5. Persistance mati (flag lama) → perilaku lama tak berubah (observe nol baris).
"""
import json
import os
import sys
import time
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))

from regime import shadow_floor_alt as sfa
from regime.config import RegimeConfig


class _StubCfg(RegimeConfig):
    """Cfg nyata (frozen) — flag di-set via dataclasses.replace."""
    def __init__(self, tmp_path=None, **kw):
        super().__init__(**kw)


class _StubST:
    def __init__(self, mcap, liq, bars=None, last_px=None):
        self.mcap_usd = mcap
        self.liquidity_usd = liq
        self.bars_4h = bars or []
        self.last_px = last_px


@pytest.fixture(autouse=True)
def _sandbox(tmp_path, monkeypatch):
    """Semua artefact ke tmp_path — nol tulis ke log produksi (pitfall K85)."""
    monkeypatch.setattr(sfa, "PATH", tmp_path / "floor_alt.jsonl", raising=False)
    monkeypatch.setattr(sfa, "TRACK_PATH", tmp_path / "track.json", raising=False)
    sfa.TRACK.clear()
    yield
    sfa.TRACK.clear()


def _mkcfg(tmp_path):
    import dataclasses
    c = _StubCfg(tmp_path)
    c = dataclasses.replace(c, shadow_floor_alt_enabled=True)
    return c


def test_track_persist_survives_reimport(tmp_path):
    cfg = _mkcfg(tmp_path)
    st = _StubST(mcap=300_000.0, liq=60_000.0)
    row = sfa.observe_blocked_alt(cfg, st, "0xabc1", "TOK", "D_MIGRATED",
                                  0.9, 10, msg="floor", ev_price=0.001,
                                  ts=1_000_000.0)
    assert row is not None
    assert sfa.TRACK["0xabc1"]["verdict"] is None
    # file track tertulis
    assert sfa.TRACK_PATH.exists()
    data = json.loads(sfa.TRACK_PATH.read_text(encoding="utf-8"))
    assert "0xabc1" in data

    # simulasi restart: TRACK dikosongkan lalu load ulang dari disk
    sfa.TRACK.clear()
    sfa._track_load()
    assert "0xabc1" in sfa.TRACK
    assert sfa.TRACK["0xabc1"]["entry_px" if "entry_px" in sfa.TRACK["0xabc1"] else "px"] == pytest.approx(0.001)


def test_reconcile_rekonstruksi_dan_tanpa_dobel(tmp_path):
    cfg = _mkcfg(tmp_path)
    t0 = time.time() - 72 * 3600  # 72 jam lalu → window 48j sudah selesai
    bars = []
    px = 0.001
    for i in range(14):  # 14 bar × 4h = 56j mencakup window 48j
        bars.append([t0 - 4 * 3600 + i * 3600 * 4, px, px * 1.6, px * 0.95, px * 1.55, 1000.0])
    st = _StubST(mcap=300_000.0, liq=60_000.0, bars=bars)
    sfa.observe_blocked_alt(cfg, st, "0xdead", "WIN1", "D_MIGRATED",
                            0.9, 10, msg="floor", ev_price=px, ts=t0)

    # kandidat belum verdict (simulasi korban restart: verdict tak tertulis)
    assert sfa.TRACK["0xdead"]["verdict"] is None

    n = sfa.reconcile(lambda tok: st)
    assert n == 1
    # verdict WIN tercatat dgn penanda reconciled
    lines = sfa.PATH.read_text(encoding="utf-8").strip().splitlines()
    verdicts = [json.loads(l) for l in lines if '"VERDICT"' in l]
    assert len(verdicts) == 1
    assert verdicts[0]["verdict"] == "WIN"
    assert verdicts[0]["reconciled"] is True

    # dobel: reconcile lagi → nol verdict baru
    n2 = sfa.reconcile(lambda tok: st)
    assert n2 == 0


def test_reconcile_window_belum_selesai_tidak_divonis(tmp_path):
    cfg = _mkcfg(tmp_path)
    t0 = time.time() - 10 * 3600  # 10 jam lalu → window 48j belum selesai
    bars = [[t0 - 3600, 0.001, 0.0012, 0.0009, 0.0011, 100.0]]
    st = _StubST(mcap=300_000.0, liq=60_000.0, bars=bars)
    sfa.observe_blocked_alt(cfg, st, "0xlive", "LIVE1", "D_MIGRATED",
                            0.9, 10, msg="floor", ev_price=0.001, ts=t0)
    n = sfa.reconcile(lambda tok: st)
    assert n == 0
    assert sfa.TRACK["0xlive"]["verdict"] is None


def test_reconcile_state_hilang_fail_open(tmp_path):
    cfg = _mkcfg(tmp_path)
    t0 = time.time() - 72 * 3600
    st = _StubST(mcap=300_000.0, liq=60_000.0)
    sfa.observe_blocked_alt(cfg, st, "0xgone", "GONE", "D_MIGRATED",
                            0.9, 10, msg="floor", ev_price=0.001, ts=t0)
    # state hilang → tidak raise, verdict tetap kosong
    n = sfa.reconcile(lambda tok: None)
    assert n == 0
    assert sfa.TRACK["0xgone"]["verdict"] is None


def test_flag_mati_nol_baris(tmp_path):
    import dataclasses
    cfg = _mkcfg(tmp_path)
    cfg = dataclasses.replace(cfg, shadow_floor_alt_enabled=False)
    st = _StubST(mcap=300_000.0, liq=60_000.0)
    row = sfa.observe_blocked_alt(cfg, st, "0xoff", "OFF", "D_MIGRATED",
                                  0.9, 10, msg="floor", ev_price=0.001)
    assert row is None
    assert sfa.TRACK == {}
