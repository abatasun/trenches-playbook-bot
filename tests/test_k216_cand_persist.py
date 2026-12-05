# -*- coding: utf-8 -*-
"""Test K216: persist _CAND seller_exhaustion — pairing tahan restart."""
import json
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, r"D:\bots\trenches-playbook-bot\src")

# round-trip: isi _CAND -> _save_cand -> kosongkan -> _load_cand -> isi kembali
from regime import seller_exhaustion as se

tmpdir = Path(tempfile.mkdtemp())
se.CAND_PATH = tmpdir / "k208_cand_state.json"

# 1) simpan kandidat dalam window 20-72j
now = time.time()
se._CAND.clear()
se._CAND["0xabc"] = {"ts": now - 25 * 3600, "score": 45, "signal": True,
                     "regime": "B_MOMENTUM", "entry_px": 0.001, "symbol": "TEST"}
se._save_cand()
assert se.CAND_PATH.exists(), "state file tidak tertulis"

# 2) simulasi restart: memori kosong -> load
se._CAND.clear()
se._load_cand()
c = se._CAND.get("0xabc")
assert c is not None, "kandidat hilang setelah load"
assert c["ts"] == now - 25 * 3600 and c["entry_px"] == 0.001

# 3) paired tidak ikut disimpan (riwayat di jsonl)
se._CAND["0xabc"]["paired"] = True
se._CAND["0xdef"] = {"ts": now - 1 * 3600, "score": 40, "signal": False, "regime": "?"}
se._save_cand()
d = json.loads(se.CAND_PATH.read_text(encoding="utf-8"))
assert "0xabc" not in d, "yang paired masih tersimpan (harusnya dibuang)"
assert "0xdef" in d

# 4) kandidat tua >7 hari dibuang saat save
se._CAND.clear()
se._CAND["0xold"] = {"ts": now - 8 * 86400, "score": 50, "signal": True, "regime": "?"}
se._save_cand()
d = json.loads(se.CAND_PATH.read_text(encoding="utf-8"))
assert "0xold" not in d, "kandidat >7d harus dibuang saat save"

# 5) observe_price lengkap pairing dari state yang di-load (round-trip penuh)
se._CAND.clear()
se._CAND["0xpair"] = {"ts": now - 30 * 3600, "score": 45, "signal": True,
                      "regime": "C_POSTPUMP", "entry_px": 0.002, "symbol": "P2",
                      "await_px": True}
se._save_cand()
se._CAND.clear()
se._load_cand()

class _Cfg:
    seller_exhaustion_enabled = True

row = se.observe_price(_Cfg(), "0xPAIR", 0.003)  # case-mismatch test juga
assert row is not None, "pairing gagal dari state hasil load"
assert row["event"] == "pair"
# fwd_ret NET = (lp/ep-1)*100 - COST_PCT*2? TIDAK — COST_PCT=0.9 adalah PERSEN
# (0.9%), rumus: raw - 0.9. 0.003/0.002 = +50% → net 49.1.
assert abs(row["fwd_ret_pct"] - ((0.003 / 0.002 - 1) * 100 - se.COST_PCT)) < 0.01, row

print("K216 persist tests: 5/5 PASS")
