# -*- coding: utf-8 -*-
"""Test offline fill_forward recorder (K250) — hermetik (tanpa jaringan).

fetch_live_price di-patch dengan fake -> deterministik, tidak kena 429/limiter.
SAMPLE_TIMES dipendekkan supaya siklus sampel selesai dalam detik.
Worker di-drain tiap tes (thread non-daemon).
"""
import json
import time
import threading

import pytest

import tools.fill_forward as ff


@pytest.fixture(autouse=True)
def _ff_env(monkeypatch, tmp_path):
    """Arahkan output ke tmp_path + drain worker antar tes."""
    monkeypatch.setattr(ff, "OUT_DIR", tmp_path)
    monkeypatch.setattr(ff, "SAMPLE_TIMES", (0.0, 1.0, 2.0))
    yield tmp_path
    ff.shutdown_all(timeout=10.0)
    ff._WORKERS.clear()
    monkeypatch.delenv("TRENCHES_FF_OFF", raising=False)


def _wait_rows(network, timeout=15.0):
    p = ff.OUT_DIR / f"{network}.jsonl"
    deadline = time.time() + timeout
    while time.time() < deadline:
        if p.exists():
            rows = [json.loads(x) for x in p.read_text().splitlines() if x.strip()]
            if rows:
                return rows
        time.sleep(0.2)
    return []


def test_kill_switch_no_op(monkeypatch):
    monkeypatch.setenv("TRENCHES_FF_OFF", "1")
    ff.record_event("net_kill", "TokKill", "BUY_TRANCHE", time.time(), 1.0)
    time.sleep(0.5)
    assert not (ff.OUT_DIR / "net_kill.jsonl").exists()


def test_input_validation():
    ff.record_event("net_valid", "", "BUY_TRANCHE", time.time(), 1.0)
    ff.record_event("net_valid", "Tok", "BUY_TRANCHE", time.time(), 0.0)
    ff.record_event("net_valid", "Tok", "BUY_TRANCHE", time.time() - 10_000, 1.0)
    ff.record_event("net_valid", "Tok", "NOTE", time.time(), 1.0)
    time.sleep(0.5)
    assert not (ff.OUT_DIR / "net_valid.jsonl").exists()


def test_valid_event_rows_fake_price(monkeypatch):
    calls = []

    def fake_fetch(network, token):
        calls.append((network, token))
        return 1.30, "fake"

    monkeypatch.setattr(ff, "fetch_live_price", fake_fetch)
    ff.record_event("net_ok", "TokA", "BUY_TRANCHE", time.time(), 1.234)
    deadline = time.time() + 10
    rows = []
    while time.time() < deadline:
        rows = _wait_rows("net_ok", timeout=1.0)
        if len(rows) >= 3:
            break
    assert len(rows) >= 3, f"baris kurang: {len(rows)}"
    assert calls and calls[0] == ("net_ok", "TokA")
    by_s = {r["sample_s"]: r for r in rows}
    assert by_s[0]["poll_price"] == 1.234
    assert by_s[0]["live_price"] == 1.30
    assert by_s[0]["src"] == "fake"
    for k in ("ts", "event_ts", "token", "side", "sample_s", "poll_price",
              "live_price", "live_ts", "src"):
        assert k in rows[0]
    # delta tercatat konsisten dgn definisi (live - poll)/poll
    r = by_s[0]
    assert abs(r["delta_pct"] - (1.30 - 1.234) / 1.234) < 1e-9


def test_fetch_fail_still_writes_row(monkeypatch):
    monkeypatch.setattr(ff, "fetch_live_price", lambda n, t: (None, None))
    ff.record_event("net_null", "TokB", "SELL_SL", time.time(), 0.5)
    rows = _wait_rows("net_null")
    assert rows, "baris tetap harus ditulis walau fetch gagal"
    assert rows[0]["live_price"] is None and rows[0]["src"] is None


def test_never_raises_bad_network():
    ff.record_event("&&&", "x", "BUY_TRANCHE", time.time(), 1.0)  # no raise


def test_shutdown_drains_threads():
    ff.shutdown_all(timeout=10.0)  # worker idle -> mati instan
    left = [t for t in threading.enumerate() if t.name.startswith("ff-recorder")]
    assert not left
