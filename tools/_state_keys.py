import glob
import json
import os

fs = sorted(glob.glob(os.path.join("logs", "live_state", "*.json")))
print("files", len(fs))
if fs:
    d = json.load(open(fs[0], encoding="utf-8"))
    print("keys", sorted(d)[:20])
for f in fs:
    s = json.load(open(f, encoding="utf-8"))
    e = s.get("entries") or []
    if e:
        print(os.path.basename(f)[:12], "n_entry=", len(e),
              "avg=", s.get("avg_entry"), "last=", e[-1].get("ts") if isinstance(e[-1], dict) else e[-1])
#MARK
