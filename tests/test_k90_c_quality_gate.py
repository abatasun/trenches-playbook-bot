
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

# 1. non-C pass-through
assert g(buy("D_MIGRATED"), 100.0, -50).kind == "BUY"
# 2. mcap < 1M -> NOTE skip
r = g(buy(), 300_000.0, +10)
assert r.kind == "NOTE" and "mcap" in r.msg, r.msg
# 3. mcap ok, holders <= 0 -> NOTE skip
r = g(buy(), 5_000_000.0, -12)
assert r.kind == "NOTE" and "holders" in r.msg, r.msg
# 4. mcap ok, holders > 0 -> pass
assert g(buy(), 5_000_000.0, +25).kind == "BUY"
# 5. fail-open: mcap None & holders None -> pass
assert g(buy(), None, None).kind == "BUY"
# 6. fail-open partial: mcap None, holders>0 -> pass; mcap ok, holders None -> pass
assert g(buy(), None, +5).kind == "BUY"
assert g(buy(), 2_000_000.0, None).kind == "BUY"
# 7. mcap exactly at boundary -> pass
assert g(buy(), 1_000_000.0, +1).kind == "BUY"

print("PASS: 8 assertions K90 C quality gate")
