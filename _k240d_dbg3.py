import csv, datetime
WIB = datetime.timezone(datetime.timedelta(hours=7))
with open(r"D:\bots\trenches-playbook-bot\logs\regime_journal.csv", encoding="utf-8") as f:
    for i, r in enumerate(csv.reader(f)):
        if "717d38" in (r[1] if r else ""):
            d = datetime.datetime.fromtimestamp(float(r[0]), WIB).strftime("%d/%H:%M")
            if d.startswith("07/"):
                print(i, len(r), d, r[4], "px=", r[5], "usd=", r[6], "out%=", r[7], "lane=", r[3])
                for j, v in enumerate(r):
                    if v and j not in (0, 1, 2, 3, 4):
                        print("   ", j, repr(v[:60]))
