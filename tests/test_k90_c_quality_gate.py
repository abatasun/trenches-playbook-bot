
"""Unit test K90 — C quality gate (mcap>=1M + holders>0). Mock-free: gate pure function."""
import sys, importlib.util
from pathlib import Path

spec = importlib.util.spec_from_file_location(
    "engine_test", r"D:/bots/trenches-playbook-bot/src/regime/engine.py")
# engine.py imports heavy deps; instead exec only the gate function source
src = open(r"D:/bots/trenches-playbook-bot/src/regime/engine.py", encoding="utf-8").read()
ns = {}
# extract _apply_c_quality_gate source only (pure function, no deps)
import re
m = re.search(r"def _apply_c_quality_gate.*?\n(?=def )", src, re.S)
assert m, "gate function not found"
# minimal Event stub
class Event:
    def __init__(self, kind, price=0.0, usd=0.0, regime="", msg=""):
        self.kind, self.price, self.usd, self.regime, self.msg = kind, price, usd, regime, msg
ns["Event"] = Event
exec(m.group(0), ns)
g = ns["_apply_c_quality_gate"]

def buy(regime="C_POSTPUMP"):
    return Event(kind="BUY", price=1.0, usd=1000, regime=regime)

# 0. keadaan live: saklar dh dibaca dari source
m = re.search(r"^K90_DH_ENABLED\s*=\s*(True|False)", src, re.M)
assert m, "K90_DH_ENABLED tidak ditemukan di engine"
ns["K90_DH_ENABLED"] = (m.group(1) == "True")

# 1. non-C pass-through
assert g(buy("D_MIGRATED"), 100.0, -50).kind == "BUY"
# 2. mcap < 1M -> NOTE skip (berlaku terlepas dari saklar dh)
r = g(buy(), 300_000.0, +10)
assert r.kind == "NOTE" and "mcap" in r.msg, r.msg
# 3. KEADAAN LIVE: bila dh dimatikan -> mcap ok + dh<=0 harus LOLOS
if not ns["K90_DH_ENABLED"]:
    assert g(buy(), 5_000_000.0, -12).kind == "BUY"
    assert g(buy(), 5_000_000.0, -999).kind == "BUY"
    print("  K90: dh-condition DIMATIKAN -> pass-through diverifikasi (2 kasus)")
# 4. LOGIKA dh tetap diuji (saklar lokal ON) supaya tidak membusuk
ns["K90_DH_ENABLED"] = True
r = g(buy(), 5_000_000.0, -12)
assert r.kind == "NOTE" and "holders" in r.msg, r.msg
assert g(buy(), 5_000_000.0, +25).kind == "BUY"
assert g(buy(), None, None).kind == "BUY"
assert g(buy(), None, +5).kind == "BUY"
assert g(buy(), 2_000_000.0, None).kind == "BUY"
assert g(buy(), 1_000_000.0, +1).kind == "BUY"
ns["K90_DH_ENABLED"] = False

print("PASS: K90 C quality gate (saklar dh dari source, logika dh diuji terpisah)")
