# -*- coding: utf-8 -*-
"""[K190g] Metadata pool wajib cache 10 mnt: 25 pool x 60 siklus/hari = 429."""
import types

from regime import engine as E


def _cfg():
    return types.SimpleNamespace(geckoterminal_base="http://x", network="solana")


def test_metadata_dicache(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    calls = {"n": 0}
    payload = {"attributes": {"base_token_price_usd": "1.0"}}

    def fake(url):
        calls["n"] += 1
        return {"data": payload}

    monkeypatch.setattr(E, "_gecko_json", fake)
    a = E._pool_meta_cached(_cfg(), "POOL1")
    b = E._pool_meta_cached(_cfg(), "POOL1")
    assert a == b == payload
    assert calls["n"] == 1, "cache tidak dipakai: %d panggilan" % calls["n"]


def test_gagal_tidak_dicache(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    state = {"n": 0}

    def fake(url):
        state["n"] += 1
        if state["n"] == 1:
            raise RuntimeError("429")
        return {"data": {"attributes": {"base_token_price_usd": "2.0"}}}

    monkeypatch.setattr(E, "_gecko_json", fake)
    try:
        E._pool_meta_cached(_cfg(), "POOL2")
    except RuntimeError:
        pass
    got = E._pool_meta_cached(_cfg(), "POOL2")
    assert got["attributes"]["base_token_price_usd"] == "2.0"
    assert state["n"] == 2
