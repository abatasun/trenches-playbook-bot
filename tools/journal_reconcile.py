import csv
import glob
import json
import os
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
J = os.path.join(ROOT, "logs", "live_journal.csv")
ST = os.path.join(ROOT, "logs", "live_state")
EX = os.path.join(ROOT, "logs", "journal_exclusions.json")
def _states():
    out = {}
    for f in glob.glob(os.path.join(ST, "*.json")):
        try:
            s = json.load(open(f, encoding="utf-8"))
        except Exception:
            continue
        t = s.get("token") or os.path.basename(f)[:44]
        out[t] = s
    return out
def _agg():
    tok = {}
    with open(J, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            t = r["token"]
            d = tok.setdefault(t, {"usd": 0.0, "units": 0.0, "sell": 0})
            k = r["kind"]
            if k.startswith("BUY"):
                d["usd"] += float(r["usd"] or 0)
                d["units"] += float(r["units"] or 0)
            elif k.startswith("SELL"):
                d["sell"] += 1
    return tok
def main(apply=False):
    st = _states()
    tok = _agg()
    cur = json.load(open(EX, encoding="utf-8")) if os.path.exists(EX) else {}
    orph = {t: d for t, d in tok.items()
            if d["usd"] > 0 and d["sell"] == 0 and t not in st}
    print("token=%d orphan=%d" % (len(tok), len(orph)))
    for t, d in orph.items():
        print(" ", t[:12], "usd=%.0f units=%.3f" % (d["usd"], d["units"]))
        cur[t] = {"reason": "EXIT_UNKNOWN: state hilang, tidak ada baris SELL",
                  "usd_in": round(d["usd"], 2), "units": round(d["units"], 6),
                  "ts": int(time.time())}
    if not apply:
        print("dry-run; tambah --apply untuk menulis")
        return orph
    json.dump(cur, open(EX, "w", encoding="utf-8"), indent=1)
    with open(J, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        for t, d in orph.items():
            w.writerow([int(time.time()), t, "NOTE", "0.00000000", "0.00",
                        "0.000000", "EXIT_UNKNOWN: %s - DIKELUARKAN dari evaluasi edge" % t[:12]])
    print("ditulis: exclusions=%d, NOTE=%d" % (len(cur), len(orph)))
    return orph
if __name__ == "__main__":
    import sys
    main(apply="--apply" in sys.argv)
