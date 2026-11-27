import csv
import json
import os

from tools import journal_reconcile as R
def _setup(tmp, rows, st_tokens):
    j = tmp / "j.csv"
    with open(j, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["ts", "token", "kind", "price", "usd", "units", "msg"])
        for r in rows:
            w.writerow(r)
    st = tmp / "st"
    os.makedirs(st, exist_ok=True)
    for t in st_tokens:
        json.dump({"token": t, "entries": [{"ts": 1}]},
                  open(st / (t[:10] + ".json"), "w", encoding="utf-8"))
    R.J = str(j)
    R.ST = str(st)
    R.EX = str(tmp / "ex.json")
def test_orphan_dan_exclusion(tmp_path):
    rows = [["1", "AAA", "BUY_TRANCHE", "1", "600", "0.4", "e1"],
            ["2", "AAA", "BUY_TRANCHE", "1", "300", "0.3", "e2"],
            ["3", "BBB", "BUY_TRANCHE", "1", "400", "0.4", "e1"],
            ["4", "BBB", "SELL_SL", "1", "-50", "0.4", "sl"]]
    _setup(tmp_path, rows, ["BBB"])
    orph = R.main(apply=True)
    assert list(orph) == ["AAA"]
    ex = json.load(open(R.EX, encoding="utf-8"))
    assert ex["AAA"]["usd_in"] == 900.0
    txt = open(R.J, encoding="utf-8").read()
    assert "EXIT_UNKNOWN" in txt
    assert "BBB" in txt
#T
