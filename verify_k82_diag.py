import os, sys
sys.path.insert(0, r"D:\bots\trenches-playbook-bot\src")
from regime import engine as E
from regime import exit_diag as D
print("open_count      :", E._open_positions_count())
print("risk_max default:", E._risk_max_open())
os.environ["RISK_MAX_OPEN"] = "12"
print("risk_max env=12 :", E._risk_max_open())
os.environ["RISK_MAX_OPEN"] = "abc"
print("risk_max env=abc:", E._risk_max_open())
os.environ.pop("RISK_MAX_OPEN", None)
print("gate @open=30   :", E._apply_max_open_gate(E.Event(kind="BUY", price=1.0, regime="A"), 30, max_open=E._risk_max_open()).kind)
print("gate @open=16   :", E._apply_max_open_gate(E.Event(kind="BUY", price=1.0, regime="A"), 16, max_open=E._risk_max_open()).kind)
print("diag DIAG       :", D.DIAG)
print("diag LIVE       :", D.LIVE_DIAG)
print("sama live?      :", D.DIAG == D.LIVE_DIAG)