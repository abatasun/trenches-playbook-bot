# -*- coding: utf-8 -*-
"""[K189c 27/11] Rekap K1: hitung WR/PF dari jurnal harus benar & read-only."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import k1_report as R  # noqa: E402

HEAD = "ts,token,kind,price,usd,units,msg\n"


def _tulis(tmp_path, body):
    p = tmp_path / "j.csv"
    p.write_text(HEAD + body, encoding="utf-8")
    return str(p)


def test_buy_sell_tertutup(tmp_path):
    p = _tulis(tmp_path, "1000,T1,BUY_TRANCHE,1.0,100,100,x\n"
                         "2000,T1,SELL_ALL,1.5,150,100,x\n"
                         "1000,T2,BUY_TRANCHE,1.0,100,100,x\n")
    closed, open_ = R.summarize(R.load(p))
    assert len(closed) == 1
    assert round(closed[0]["pnl"], 2) == 50.0
    assert round(closed[0]["roi"], 1) == 50.0
    assert len(open_) == 1


def test_note_diabaikan(tmp_path):
    p = _tulis(tmp_path, "1000,T1,NOTE,0,0,0,catatan\n")
    assert R.load(p) == {}


def test_partial_sell_pakai_porsi(tmp_path):
    p = _tulis(tmp_path, "1000,T1,BUY_TRANCHE,1.0,100,100,x\n"
                         "2000,T1,SELL_HALF,2.0,100,50,x\n")
    closed, _ = R.summarize(R.load(p))
    assert round(closed[0]["pnl"], 2) == 50.0
