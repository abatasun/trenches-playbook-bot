# -*- coding: utf-8 -*-
"""K262 test — shadow fast-cut "dead-entry" (log-only, kontrak shadow kanon).

Latar (kajian exit fase-3 31/12): 81/105 NOMFE-loss mfe<1% Σ-$341; sim cut
flat hemat ≈ +$280/30h; OOS split tanda sama. Kontrak: NOL efek keputusan,
fail-open, dedupe per posisi, rollback 1 flag.
"""
import json
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from regime import config, shadow_fastcut as sfc
from regime.shadow_fastcut import observe_close, observe_tick


class _Cfg:
    fast_cut_shadow_enabled = True
    fast_cut_mfe_pct = 1.0


class _CfgOff(_Cfg):
    fast_cut_shadow_enabled = False


def setup_function(fn):
    sfc.reset()


def test_hit_tulis_baris_saat_mfe_rendah(tmp_path, monkeypatch):
    monkeypatch.setattr(sfc, "PATH", tmp_path / "fc.jsonl")
    out = observe_tick(_Cfg(), "tokfastcut1", "SYM", "B_MOMENTUM",
                       live_px=0.99, entry_px=1.0, bars=2,
                       trail_peak=1.0, ts=1700000000.0)
    assert out is True
    rows = [json.loads(l) for l in open(tmp_path / "fc.jsonl", encoding="utf-8")]
    assert len(rows) == 1 and rows[0]["event"] == "hit"
    assert rows[0]["mfe_now_pct"] == 0.0 and rows[0]["bars"] == 2


def test_mfe_tinggi_tidak_tulis(tmp_path, monkeypatch):
    monkeypatch.setattr(sfc, "PATH", tmp_path / "fc.jsonl")
    out = observe_tick(_Cfg(), "tokfastcut2", "SYM", "B_MOMENTUM",
                       live_px=1.05, entry_px=1.0, bars=3,
                       trail_peak=1.10, ts=1700000000.0)
    assert out is False
    assert not (tmp_path / "fc.jsonl").exists()


def test_bars_kurang_dari_2_tidak_tulis(tmp_path, monkeypatch):
    monkeypatch.setattr(sfc, "PATH", tmp_path / "fc.jsonl")
    out = observe_tick(_Cfg(), "tokfastcut3", "SYM", "B_MOMENTUM",
                       live_px=0.99, entry_px=1.0, bars=1,
                       trail_peak=1.0, ts=1700000000.0)
    assert out is False
    assert not (tmp_path / "fc.jsonl").exists()


def test_dedupe_per_posisi(tmp_path, monkeypatch):
    monkeypatch.setattr(sfc, "PATH", tmp_path / "fc.jsonl")
    observe_tick(_Cfg(), "tokfastcut4", "SYM", "C_POSTPUMP",
                 0.99, 1.0, bars=2, trail_peak=1.0, ts=1700000000.0)
    again = observe_tick(_Cfg(), "tokfastcut4", "SYM", "C_POSTPUMP",
                         0.98, 1.0, bars=2, trail_peak=1.0, ts=1700000090.0)
    assert again is True  # tracked (tak menulis baris kedua)
    rows = [json.loads(l) for l in open(tmp_path / "fc.jsonl", encoding="utf-8")]
    assert len(rows) == 1


def test_flag_off_tidak_tulis(tmp_path, monkeypatch):
    monkeypatch.setattr(sfc, "PATH", tmp_path / "fc.jsonl")
    out = observe_tick(_CfgOff(), "tokfastcut5", "SYM", "B_MOMENTUM",
                       0.99, 1.0, bars=2, trail_peak=1.0, ts=1700000000.0)
    assert out is False
    assert not (tmp_path / "fc.jsonl").exists()


def test_close_melengkapi_outcome(tmp_path, monkeypatch):
    monkeypatch.setattr(sfc, "PATH", tmp_path / "fc.jsonl")
    observe_tick(_Cfg(), "tokfastcut6", "SYM", "B_MOMENTUM",
                 0.99, 1.0, bars=2, trail_peak=1.0, ts=1700000000.0)
    out = observe_close(_Cfg(), "tokfastcut6", outcome_pct=-1.8, usd=-1.8,
                        exit_reason="K85 real-time trailing: ...",
                        mfe_pct=0.4, ts=1700003600.0)
    assert out is True
    rows = [json.loads(l) for l in open(tmp_path / "fc.jsonl", encoding="utf-8")]
    assert len(rows) == 2 and rows[1]["event"] == "close"
    assert rows[1]["outcome_pct"] == -1.8
    # setelah close, token boleh tracked lagi (posisi baru)
    assert observe_close(_Cfg(), "tokfastcut6", 0, 0) is False


def test_close_tanpa_hit_tidak_tulis(tmp_path, monkeypatch):
    monkeypatch.setattr(sfc, "PATH", tmp_path / "fc.jsonl")
    out = observe_close(_Cfg(), "toktidakada", outcome_pct=1.0, usd=1.0)
    assert out is False
    assert not (tmp_path / "fc.jsonl").exists()


def test_fail_open_input_aneh(tmp_path, monkeypatch):
    monkeypatch.setattr(sfc, "PATH", tmp_path / "fc.jsonl")
    # px None / 0 / NaN / bars aneh — tidak boleh raise
    assert observe_tick(_Cfg(), "tokfc7", "S", "B", None, 1.0, 2, 1.0) is False
    assert observe_tick(_Cfg(), "tokfc8", "S", "B", 0.0, 1.0, 2, 1.0) is False
    assert observe_tick(_Cfg(), "tokfc9", "S", "B", float("nan"), 1.0, 2, 1.0) is False
    assert observe_tick(_Cfg(), "tokfc10", "S", "B", 0.99, 1.0, "dua", 1.0) is False
    assert not (tmp_path / "fc.jsonl").exists()


def test_config_default_aktif():
    cfg = config.RegimeConfig()
    assert cfg.fast_cut_shadow_enabled is True
    assert cfg.fast_cut_mfe_pct == 1.0


def test_path_jsonl_di_logs():
    assert str(sfc.PATH).replace("/", "\\").endswith(
        "logs\\regime_shadow_fastcut.jsonl")
