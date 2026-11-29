import json
import types

from regime import engine as E
def test_fdv_dari_supply(monkeypatch, tmp_path):
    p = tmp_path / "c.json"
    p.write_text(json.dumps({"info|sol:TOK": {"data": {"total_supply": "1000"}}}),
                 encoding="utf-8")
    # [K207-fix] variabel path di-rename dari _GMGN_CACHE (tabrakan dgn dict K84)
    monkeypatch.setattr(E, "_GMGN_INFO_JSON", str(p))
    monkeypatch.setattr(E, "_dexscreener_snapshot", lambda *a, **k: {
        "price": 0.5, "mcap": 0, "liq": 10.0, "base": "TOK", "quote": "SOL",
        "created_ms": 1700000000000})
    pay = E._ds_pool_payload("TOK", "P1", "solana")
    assert float(pay["attributes"]["fdv_usd"]) == 500.0
def test_tanpa_supply_tetap_nol(monkeypatch, tmp_path):
    monkeypatch.setattr(E, "_GMGN_INFO_JSON", str(tmp_path / "nope.json"))
    monkeypatch.setattr(E, "_dexscreener_snapshot", lambda *a, **k: {
        "price": 0.5, "mcap": 0, "liq": 10.0, "base": "TOK", "quote": "",
        "created_ms": None})
    pay = E._ds_pool_payload("TOK", "P1", "solana")
    assert float(pay["attributes"]["fdv_usd"]) == 0.0
