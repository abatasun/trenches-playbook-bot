# -*- coding: utf-8 -*-
"""K190g: cache in-memory metadata pool (10 mnt).
K190h: DexScreener-first untuk solana -> 429 Gecko tak menggagalkan pool.
"""
import types

from regime import engine as E
def _cfg(net="solana"):
    return types.SimpleNamespace(geckoterminal_base="http://127.0.0.1:9",
                                 network=net)


def _payload(base="solana_TOK"):
    return {"attributes": {"base_token_price_usd": "1.5", "fdv_usd": "9e5",
                           "reserve_in_usd": "5e4",
                           "pool_created_at": "2026-11-01T00:00:00Z"},
            "relationships": {"base_token": {"data": {"id": base}},
                              "quote_token": {"data": {"id": "solana_SO111"}}}}


def test_gecko_cache_hit(monkeypatch):
    E._META_CACHE.clear()
    calls = []

    def g(url):
        calls.append(url)
        return {"data": _payload()}

    monkeypatch.setattr(E, "_gecko_json", g)
    monkeypatch.setattr(E, "_dexscreener_snapshot", lambda *a, **k: None)
    a = E._pool_meta_cached(_cfg("robinhood"), "P1", "TOK")
    b = E._pool_meta_cached(_cfg("robinhood"), "P1", "TOK")
    assert a is b
    assert len(calls) == 1


def test_ds_first_no_gecko(monkeypatch):
    E._META_CACHE.clear()
    calls = []

    def g(url):
        calls.append(url)
        raise AssertionError("Gecko tidak boleh dipanggil: " + url)

    monkeypatch.setattr(E, "_gecko_json", g)
    monkeypatch.setattr(E, "_dexscreener_snapshot",
                        lambda *a, **k: {"price": 0.25, "mcap": 5e5, "liq": 4e4,
                                         "vol24": 1e4, "pair": "P9", "dex": "pump",
                                         "created_ms": 1793000000000,
                                         "base": "TOK", "quote": "SO111"})
    d = E._pool_meta_cached(_cfg("solana"), "P9", "TOK")
    assert d["attributes"]["base_token_price_usd"] == "0.25"
    assert d["relationships"]["base_token"]["data"]["id"] == "solana_TOK"
    assert d["attributes"]["pool_created_at"].startswith("20")
    assert calls == []


def test_ds_empty_falls_back(monkeypatch):
    E._META_CACHE.clear()
    monkeypatch.setattr(E, "_dexscreener_snapshot", lambda *a, **k: None)
    monkeypatch.setattr(E, "_gecko_json", lambda url: {"data": _payload()})
    d = E._pool_meta_cached(_cfg("solana"), "P3", "TOK")
    assert d["relationships"]["base_token"]["data"]["id"] == "solana_TOK"

