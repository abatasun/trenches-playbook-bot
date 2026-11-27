# -*- coding: utf-8 -*-
"""[K188e 27/11] Test matematika counterfactual floor Solana (_sol_floor_cf.py).

Diuji tanpa API:
  - _find_setups: deteksi pump/retrace/reclaim, tanpa bar masa depan
  - _outcome: tie-break bar yang sentuh TP dan SL -> DEAD (konservatif)
  - bucket mcap: batas band bersambung tanpa celah
"""
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _load():
    spec = importlib.util.spec_from_file_location(
        "solcf", ROOT / "tools" / "_sol_floor_cf.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


CF = _load()
START = 1787000000


def _bars(closes):
    """Bar format probe: [ts, o, h, l, c, v]."""
    return [[START + i * 3600, c, c, c, c, 1000.0] for i, c in enumerate(closes)]


def _pump_then_reclaim(peak=4.0, retrace_to=2.0, reclaim=3.3):
    """96 bar datar 1.0, pump ke peak, retrace, reclaim (>=80% peak), ekor."""
    return [1.0] * 96 + [peak] + [retrace_to] * 3 + [reclaim] * 4 + [1.0] * 20


class TestFindSetups:
    def test_satu_setup_terdeteksi(self):
        out = CF._find_setups(_bars(_pump_then_reclaim()))
        assert len(out) == 1
        s = out[0]
        assert s["i"] >= 96 and s["entry"] > 0 and s["peak_bar"] > s["entry"] * 0.9

    def test_tanpa_pump_tidak_ada_setup(self):
        assert CF._find_setups(_bars([1.0] * 160)) == []

    def test_pump_kecil_tidak_lolos(self):
        closes = [1.0] * 96 + [1.3] * 3 + [1.1] * 3 + [1.15] * 20
        assert CF._find_setups(_bars(closes)) == []

    def test_tidak_pakai_bar_masa_depan(self):
        """Setup di bar i harus sama walau bar setelah i dihapus."""
        full = _pump_then_reclaim()
        out_full = CF._find_setups(_bars(full))
        assert out_full, "butuh minimal satu setup"
        i = out_full[0]["i"]
        cut = CF._find_setups(_bars(full[:i + 1]))
        assert [x["i"] for x in cut] == [i]


class TestOutcome:
    def test_win_lebih_dulu(self):
        b = _bars([1.0, 1.1, 1.7, 2.0, 2.0, 2.0])
        r = CF._outcome(b, 0, b[0][4])
        assert r["verdict"] == "WIN" and r["peak_pct"] >= CF.WIN_PCT

    def test_dead_lebih_dulu(self):
        b = _bars([1.0, 0.9, 0.6, 0.5, 0.5, 0.5])
        r = CF._outcome(b, 0, b[0][4])
        assert r["verdict"] == "DEAD"

    def test_bar_sentuh_keduanya_dihitung_dead(self):
        """High +60% dan low -40% di bar yang sama: urutan tak diketahui -> DEAD."""
        b = _bars([1.0, 1.0, 1.0])
        b[1][2] = 1.6
        b[1][3] = 0.6
        r = CF._outcome(b, 0, b[0][4])
        assert r["verdict"] == "DEAD"

    def test_flat_bila_tidak_sentuh_apa_apa(self):
        b = _bars([1.0] * 10)
        r = CF._outcome(b, 0, b[0][4])
        assert r["verdict"] == "FLAT"
        assert abs(r["end_pct"]) < 1e-9


class TestBucket:
    def test_batas_band_urut_dan_bersambung(self):
        los = [lo for lo, _hi, _lbl in CF.BUCKETS]
        assert los == sorted(los)
        for a, b in zip(CF.BUCKETS, CF.BUCKETS[1:]):
            assert a[1] == b[0], "batas harus bersambung tanpa celah"

    def test_lookup_mcap(self):
        assert CF._bucket(50_000.0) == "<100k"
        assert CF._bucket(120_000.0) == "100-250k"
        assert CF._bucket(499_999.0) == "250-500k"
        assert CF._bucket(600_000.0) == "500k-1M"
        assert CF._bucket(5_000_000.0) == ">=1M"
