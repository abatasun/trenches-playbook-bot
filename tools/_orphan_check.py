import glob
import json
import os

for f in glob.glob(os.path.join("logs", "live_state", "*.json")):
    s = json.load(open(f, encoding="utf-8"))
    t = s.get("token") or os.path.basename(f)[:10]
    if t.startswith("6SyCrk") or t.startswith("3C5YE"):
        print(t[:10], "state=", s.get("state"), "sl=", s.get("sl_triggered"),
              "tp_used=", s.get("tp_tiers_used"), "n_entry=", len(s.get("entries") or []))
print("--- done")
