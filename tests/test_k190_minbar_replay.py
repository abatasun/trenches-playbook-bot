# -*- coding: utf-8 -*-
"""[K190 27/11] Harness min-bars: agregat benar & gate tidak bikin entry palsu."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import minbar_ab_replay as M  # noqa: E402


def test_summarize_pf_dan_wr():
    rows = [{"realized": 100.0, "entries": 1}, {"realized": -50.0, "entries": 1}]
    s = M.summarize(rows)
    assert s["pools"] == 2
    assert s["wr"] == 50.0
    assert s["pf"] == 2.0
    assert s["pnl"] == 50.0


def test_summarize_kosong_aman():
    s = M.summarize([])
    assert s["pools"] == 0 and s["pf"] == 0.0


def test_min_bars_lebih_besar_dari_data(tmp_path):
    p = tmp_path / "pool.csv"
    baris = ["ts,open,high,low,close,volume_usd"]
    baris += ["%d,1,1.1,0.9,1.0,1000" % (i * 3600) for i in range(20)]
    p.write_text("\n".join(baris), encoding="utf-8")
    bars = M.load(str(p))
    assert len(bars) == 20
    r = M.run_pool(bars, 20)
    assert r["entries"] == 0
    assert r["realized"] == 0.0
