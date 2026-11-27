# -*- coding: utf-8 -*-
"""[K189 27/11] Reroute kuota: collector/K1 lepas dari Gecko.

Probe 27/11: 4 dari 6 request Gecko tetap 429 walau jeda 25s (kuota habis
diserap lane live). Jadi collector wajib bisa jalan tanpa Gecko:
discovery GMGN trending -> pool via DexScreener -> candle GMGN.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import tools.collect as C  # noqa: E402


PAIR = {"pair": {"chainId": "solana", "pairAddress": "POOL1",
                 "baseToken": {"address": "TOK1"},
                 "priceUsd": "0.42", "liquidity": {"usd": 55000.0},
                 "volume": {"h24": 120000.0}, "pairCreatedAt": 1700000000000}}


def test_dex_pair_ambil_base_token(monkeypatch):
    monkeypatch.setattr(C, "_get_with_backoff", lambda url: PAIR)
    d = C._dex_pair("POOL1")
    assert d["token"] == "TOK1"
    assert abs(d["liquidity"] - 55000.0) < 1e-6
    assert abs(d["price"] - 0.42) < 1e-9


def test_dex_pair_pilih_pair_likuid_terbesar(monkeypatch):
    pairs = [dict(PAIR["pair"], pairAddress="KECIL", liquidity={"usd": 1000.0}),
             dict(PAIR["pair"], pairAddress="BESAR", liquidity={"usd": 90000.0})]
    monkeypatch.setattr(C, "_get_with_backoff", lambda url: {"pairs": pairs})
    assert C._dex_pool_for_token("TOK1") == "BESAR"


def test_fetch_ohlcv_prefer_gmgn_tanpa_gecko(monkeypatch):
    dipanggil = {}

    def fake_kline(addr, chain, resolution="1h", max_candles=1000):
        dipanggil["addr"] = addr
        return [[1700000000, 1.0, 1.1, 0.9, 1.0, 10.0]]

    def boom(url):
        raise AssertionError("Gecko tidak boleh dipanggil di mode gmgn")

    monkeypatch.setattr(C, "_get_with_backoff", boom)
    import trenches.gmgn_kline as GK
    monkeypatch.setattr(GK, "gmgn_kline", fake_kline)
    cfg = type("Cfg", (), {"network": "solana", "geckoterminal_base": "x"})()
    rows = C.fetch_ohlcv(cfg, "POOL1", token_address="TOK1", prefer="gmgn")
    assert dipanggil["addr"] == "TOK1"
    assert len(rows) == 1
