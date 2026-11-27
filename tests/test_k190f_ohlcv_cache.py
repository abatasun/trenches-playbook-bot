# -*- coding: utf-8 -*-
"""K190f: cache in-memory OHLCV per pool."""
import time
import types

from regime import engine as E
def _cfg():
    return types.SimpleNamespace(geckoterminal_base="http://127.0.0.1:9",
                                 network="solana")


def test_cache_hit(monkeypatch):
    E._OHLCV_CACHE.clear()
    calls = []

    def fake(url):
        calls.append(url)
        return {"data": {"attributes": {"ohlcv_list": [[3, 1, 1, 1, 1, 1],
                                                      [1, 1, 1, 1, 1, 1]]}}}

    monkeypatch.setattr(E, "_gecko_json", fake)
    a = E._oh_gecko(_cfg(), "POOLX")
    b = E._oh_gecko(_cfg(), "POOLX")
    assert a == b == [[1, 1, 1, 1, 1, 1], [3, 1, 1, 1, 1, 1]]
    assert len(calls) == 1


def test_cache_expired(monkeypatch):
    E._OHLCV_CACHE.clear()
    calls = []

    def fake(url):
        calls.append(url)
        return {"data": {"attributes": {"ohlcv_list": [[1, 1, 1, 1, 1, 1]]}}}

    monkeypatch.setattr(E, "_gecko_json", fake)
    E._oh_gecko(_cfg(), "P2")
    E._OHLCV_CACHE["P2"] = (time.time() - 5000, [[1, 1, 1, 1, 1, 1]])
    E._oh_gecko(_cfg(), "P2")
    assert len(calls) == 2

