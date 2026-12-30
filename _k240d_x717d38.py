import csv, datetime
WIB = datetime.timezone(datetime.timedelta(hours=7))
with open(r"D:\bots\trenches-playbook-bot\logs\regime_journal.csv", encoding="utf-8") as f:
    for r in csv.reader(f):
        if len(r) > 33 and "0x717d38" in r[1] and r[4] in ("BUY", "SELL"):
            ts = float(r[0])
            d = datetime.datetime.fromtimestamp(ts, WIB).strftime("%d/%H:%M")
            print(d, r[4], r[2], "usd=", r[6], "out%=", r[7], "hd=", r[9], "mcap=", r[14], "exit_reason=", r[32])
