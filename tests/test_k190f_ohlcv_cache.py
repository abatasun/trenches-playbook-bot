# -*- coding: utf-8 -*-
"""[K190f] _oh_gecko wajib cache: 3x panggilan per pool per siklus = 3x kuota."""
import types

from regime import engine as E


def _cfg():
    return types.SimpleNamespace(geckoterminal_base="http://127.0.0.1:9",
                                network="solana")


def test_oh_gecko_cache_hit(tmp_path, monkeypatch):
    calls = []

    def fake(url):
        calls.append(url)
        return {"data": {"attributes": {"ohlcv_list": [[3, 1, 1, 1, 1, 1],
                                                       [1, 1, 1, 1, 1, 1]]}}}

    monkeypatch.setattr(E, "_gecko_json", fake)
    monkeypatch.chdir(tmp_path)
    a = E._oh_gecko(_cfg(), "POOLX")
    b = E._oh_gecko(_cfg(), "POOLX")
    assert a == b == [[1, 1, 1, 1, 1, 1], [3, 1, 1, 1, 1, 1]]
    assert len(calls) == 1, "panggilan kedua harus dari cache, bukan network"


def test_oh_gecko_cache_expired(tmp_path, monkeypatch):
    import os
    import time
    calls = []

    def fake(url):
        calls.append(url)
        return {"data": {"attributes": {"ohlcv_list": [[1, 1, 1, 1, 1, 1]]}}}

    monkeypatch.setattr(E, "_gecko_json", fake)
    monkeypatch.chdir(tmp_path)
    E._oh_gecko(_cfg(), "P2")
    fp = os.path.join("cache", "ohlcv4h", "P2.json")
    old = time.time() - 5000
    os.utime(fp, (old, old))
    E._oh_gecko(_cfg(), "P2")
    assert len(calls) == 2, "TTL lewat -> wajib fetch ulang"
