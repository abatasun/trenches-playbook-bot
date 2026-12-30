# K240d — Uji filter kualitas entry lane C (RH). READ-ONLY, 0 API.
#
# Metode: fitur dari baris BUY C (gate-safe, tersedia saat entry):
#   vol_ratio, retrace_pct, holders_delta, mcap_usd, entry_cost_pct, jam WIB.
# DESAIN di TRAIN (entry 28/11-02/12): winner = usd>0, loser = usd<0.
#   Pilih MAKS 4 kandidat threshold mechanism-driven, tulis, lalu eval OOS buta.
# VONIS per kandidat (OOS): lolos jika PnL terblokir <= -20 (memang sumber rugi)
#   DAN PnL yang terselamatkan (terblokir positif) <= 50% nilai blokirnya
#   (anti-G2: jangan blok winner besar).
import csv, datetime
from collections import defaultdict

WIB = datetime.timezone(datetime.timedelta(hours=7))
START = datetime.datetime(2026, 11, 28, tzinfo=WIB).timestamp()
OOS = datetime.datetime(2026, 12, 3, tzinfo=WIB).timestamp()

def fnum(s, d=None):
    try:
        v = float(s)
        return v
    except (TypeError, ValueError):
        return d

buys = {}
rows_c = []
with open(r"D:\bots\trenches-playbook-bot\logs\regime_journal.csv", encoding="utf-8") as f:
    for r in csv.reader(f):
        if len(r) <= 33 or r[4] not in ("BUY", "SELL"):
            continue
        ts, tok = float(r[0]), r[1]
        if r[3] != "C_POSTPUMP" or ts < START:
            continue
        if r[4] == "BUY":
            buys.setdefault(tok, []).append({
                "ts": ts, "sym": r[2], "usd": fnum(r[6], 0.0),
                "vol": fnum(r[12]), "retrace": fnum(r[13]),
                "hd": fnum(r[9]), "mcap": fnum(r[14]),
                "ec": fnum(r[15]), "hour": datetime.datetime.fromtimestamp(ts, WIB).hour,
            })
        else:
            b = buys.get(tok)
            if b:
                rows_c.append((b.pop(0), fnum(r[6], 0.0)))  # FIFO

print(f"C trades (FIFO pairing): n={len(rows_c)}")
for label, lo, hi in (("TRAIN", START, OOS), ("OOS  ", OOS, 1e18)):
    sel = [(b, u) for b, u in rows_c if lo <= b["ts"] < hi]
    w = [1 for _, u in sel if u > 0]
    print(f"  {label}: n={len(sel)} Σ={sum(u for _, u in sel):+.2f} win={len(w)}")

def table(feats, lo, hi):
    sel = [(b, u) for b, u in rows_c if lo <= b["ts"] < hi]
    out = {}
    for name in feats:
        vals = [b[name] for b, _ in sel if b[name] is not None]
        vals_w = [b[name] for b, u in sel if u > 0 and b[name] is not None]
        vals_l = [b[name] for b, u in sel if u <= 0 and b[name] is not None]
        med = lambda x: sorted(x)[len(x)//2] if x else None
        out[name] = (med(vals_w), med(vals_l), len(vals))
    return out

FEATS = ["vol", "retrace", "hd", "mcap", "ec", "hour"]
tr = table(FEATS, START, OOS)
print("\nTRAIN median (winner vs loser):")
for k, (mw, ml, n) in tr.items():
    fw = f"{mw:.3g}" if mw is not None else "-"
    fl = f"{ml:.3g}" if ml is not None else "-"
    print(f"  {k:<8} win={fw:>10}  lose={fl:>10}  (n={n})")

# Kandidat prereg (dari mekanisme + tabel TRAIN di atas, ditulis sebelum eval OOS):
#   F1 vol_ratio >= 1.0   (demand hidup, standar B quality)
#   F2 holders_delta > 0  (akumulasi on-chain positif saat entry)
#   F3 retrace_pct <= 60  (jangan kejar token yang sudah ambruk dalam; G2 uji 70-80 gugur, 60 beda sisi)
#   F4 entry_cost_pct <= 2 (biaya masuk murah = spread sehat)
CANDS = [
    ("F1 vol>=1.0",   lambda b: (b["vol"] is not None and b["vol"] >= 1.0)),
    ("F2 hd>0",       lambda b: (b["hd"] is not None and b["hd"] > 0)),
    ("F3 retrace<=60",lambda b: (b["retrace"] is not None and b["retrace"] <= 60)),
    ("F4 ec<=2",      lambda b: (b["ec"] is not None and b["ec"] <= 2)),
]
print("\nEval kandidat (kept=lolos filter, blocked=terblokir):")
for name, fn in CANDS:
    line = f"  {name:<14}"
    for label, lo, hi in (("TRAIN", START, OOS), ("OOS", OOS, 1e18)):
        kept = [u for b, u in rows_c if lo <= b["ts"] < hi and fn(b)]
        block = [u for b, u in rows_c if lo <= b["ts"] < hi and not fn(b)]
        line += f"| {label} kept={sum(kept):+7.2f}(n={len(kept)}) blocked={sum(block):+7.2f}(n={len(block)}) "
    print(line)

# Komposisi loser OOS utk konteks
print("\nOOS loser detail (fitur entry):")
for b, u in rows_c:
    if b["ts"] >= OOS and u < -10:
        print(f"  {b['sym']:<10} {u:+8.2f}  vol={b['vol']} retr={b['retrace']} hd={b['hd']} mcap={b['mcap']:.3g} ec={b['ec']} jam={b['hour']}")
