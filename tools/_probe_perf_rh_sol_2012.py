# -*- coding: utf-8 -*-
# Probe read-only: WR/PF/PnL engine regime per chain (SOL & RH/4663), FIFO BUY->SELL
# Mengikuti bot-performance-review: sidecar koreksi (RH), outcome_pct, window 7/30/all,
# PF ex-top-3, screen phantom >400 USD, entry-chain vs close-chain
import csv, json, os, sys, time
from collections import defaultdict, deque
from datetime import datetime, timezone, timedelta

WIB = timezone(timedelta(hours=7))
NOW = time.time()

REPO_RH = "D:/bots/trenches-playbook-bot"
REPO_SOL = "D:/bots/trenches-solana"
OUT = []

def p(*a):
    OUT.append(" ".join(str(x) for x in a))

sys.path.insert(0, os.path.join(REPO_RH, "tools"))
import journal_sidecar as js

def f(x):
    try:
        v = float(x)
        return v if v == v else None
    except Exception:
        return None

def tss(ts):
    return datetime.fromtimestamp(int(ts), WIB).strftime("%d/%m %H:%M")

def load_journal(path):
    rows = []
    with open(path, newline="", encoding="utf-8-sig") as fh:
        for r in csv.DictReader(fh):
            try:
                r["_ts"] = int(float(r["ts"]))
            except Exception:
                continue
            rows.append(r)
    rows.sort(key=lambda r: r["_ts"])
    return rows

def fifo_pairs(rows):
    """FIFO BUY->SELL per token. outcome dari outcome_pct SELL; usd signed RH; usd BUY lot utk sizing."""
    queues = defaultdict(deque)
    pairs = []
    for r in rows:
        k = (r.get("event_kind") or "").upper()
        tok = r.get("token") or ""
        if k == "BUY":
            usd = f(r.get("usd")) or 0.0
            if usd > 0:
                queues[tok].append({"ts": r["_ts"], "usd": usd, "reg": r.get("regime") or "?"})
        elif k in ("SELL", "EXIT"):
            oc = f(r.get("outcome_pct"))
            usd_signed = f(r.get("usd"))
            if queues[tok]:
                b = queues[tok].popleft()
                pairs.append({"tok": tok, "sym": r.get("symbol") or "", "ts_b": b["ts"], "ts_s": r["_ts"],
                              "reg": b["reg"], "reg_exit": r.get("regime") or "?",
                              "oc": oc, "usd_lot": b["usd"], "usd_signed": usd_signed,
                              "msg": (r.get("msg") or "")[:80],
                              "exit_reason": r.get("exit_reason") or ""})
    return pairs, queues

def stats(grp):
    if not grp:
        return {"n": 0}
    # prefer signed usd (RH has it) else lot*outcome (SOL)
    def pnl(c):
        if c["usd_signed"] is not None:
            return c["usd_signed"]
        if c["oc"] is not None and c["usd_lot"]:
            return c["usd_lot"] * c["oc"] / 100.0
        return None
    pnls = [(c, pnl(c)) for c in grp]
    pnls = [(c, v) for c, v in pnls if v is not None]
    if not pnls:
        return {"n": len(grp), "n_nopnl": len(grp)}
    vals = [v for _, v in pnls]
    wins = [v for v in vals if v > 0]
    losses = [v for v in vals if v <= 0]
    gp = sum(wins)
    gl = -sum(losses)
    pf = (gp / gl) if gl > 0 else float("inf")
    # PF ex-top-3 winner
    v_sorted = sorted(vals, reverse=True)
    w2 = [v for v in v_sorted[3:] if v > 0]
    gp2 = sum(w2)
    pf2 = (gp2 / gl) if gl > 0 and w2 else 0.0
    return {
        "n": len(vals),
        "wr": round(100.0 * len(wins) / len(vals), 1),
        "pf": round(pf, 2) if pf != float("inf") else None,
        "pf_x3": round(pf2, 2),
        "net": round(sum(vals), 0),
        "avg": round(sum(vals) / len(vals), 1),
        "avgw": round(gp / len(wins), 0) if wins else None,
        "avgl": round(-sum(losses) / len(losses), 0) if losses else None,
        "gp": round(gp, 0), "gl": round(gl, 0),
    }

def fmt_stats(s):
    if s.get("n") == 0:
        return "n=0"
    base = f"n={s['n']} WR={s.get('wr','?')}% PF={s.get('pf')} net=${s.get('net',0):+,.0f}"
    if "n_nopnl" in s:
        base += f" (tanpa PnL terukur)"
    return base

def probe_chain(label, repo, use_sidecar, use_suspect_screen):
    p("")
    p(f"######## {label} ########")
    J = os.path.join(repo, "logs", "regime_journal.csv")
    if not os.path.exists(J):
        p("JURNAL TIDAK ADA:", J)
        return
    st = os.stat(J)
    p(f"jurnal: {J}")
    p(f"mtime: {tss(st.st_mtime)} | size {st.st_size/1e6:.2f} MB")
    rows = load_journal(J)
    buys = [r for r in rows if (r.get("event_kind") or "").upper() == "BUY"]
    sells = [r for r in rows if (r.get("event_kind") or "").upper() in ("SELL", "EXIT")]
    p(f"rows={len(rows)} BUY={len(buys)} SELL={len(sells)} span {tss(rows[0]['_ts'])} -> {tss(rows[-1]['_ts'])}")

    corr = js.load_corrections() if use_sidecar else {}
    if use_sidecar:
        p(f"sidecar koreksi: {len(corr)} baris (Σ non-nol {sum(1 for c in corr.values() if (c.get('usd_real') or 0))})")

    pairs, leftover = fifo_pairs(rows)
    openq = {t: len(q) for t, q in leftover.items() if q}
    p(f"pasangan closed (FIFO): {len(pairs)} | token masih open (lot tersisa): {len(openq)}")

    # phantom screen: |usd_signed| >= 400 atau 'intra-bar' (aturan 09/12, K-lane RH)
    sus = []
    for c in pairs:
        u = c["usd_signed"]
        if u is not None and (abs(u) >= 400 or "intra-bar" in c["msg"]):
            sus.append(c)
    if use_suspect_screen:
        p(f"screen phantom: {len(sus)} baris |usd|>=400/intra-bar -> dikarantina utk angka bersih")
        pairs_clean = [c for c in pairs if c not in sus]
    else:
        pairs_clean = pairs

    for cname, grp in [("MENTAH", pairs), ("BERSIH (phantom dikarantina)", pairs_clean)]:
        p(f"-- {cname}: ALL {fmt_stats(stats(grp))}")
        for d in (7, 30):
            g = [c for c in grp if c["ts_s"] >= NOW - d * 86400]
            p(f"   {d}h: {fmt_stats(stats(g))}")

    # breakdown per regime (BERSIH, window 30h + all)
    p("-- per regime (bersih, ALL):")
    regs = defaultdict(list)
    for c in pairs_clean:
        regs[c["reg"]].append(c)
    for reg, g in sorted(regs.items(), key=lambda x: -len(x[1])):
        p(f"   {reg:14s} {fmt_stats(stats(g))}")

    # top winners/losers (bersih, all)
    def pnl(c):
        if c["usd_signed"] is not None:
            return c["usd_signed"]
        if c["oc"] is not None and c["usd_lot"]:
            return c["usd_lot"] * c["oc"] / 100.0
        return 0.0
    g_clean = sorted(pairs_clean, key=lambda c: pnl(c))
    p("-- top 5 loser (bersih):")
    for c in g_clean[:5]:
        p(f"   {tss(c['ts_s'])} {c['sym'][:10]:10s} {c['reg']:12s} {pnl(c):+9.0f}  {c['msg'][:55]}")
    p("-- top 5 winner (bersih):")
    for c in g_clean[-5:][::-1]:
        p(f"   {tss(c['ts_s'])} {c['sym'][:10]:10s} {c['reg']:12s} {pnl(c):+9.0f}  {c['msg'][:55]}")

    # jendela pasca-gate terakhir utk SOL (entry-based): K249b freeze 28/12? gunakan 01/12
    # window pasca K240/K252: 30 hari entry
    p("-- entry-based 30h terakhir (BUY >= 30h lalu, close berapa pun):")
    ent30 = [c for c in pairs_clean if c["ts_b"] >= NOW - 30 * 86400]
    p(f"   {fmt_stats(stats(ent30))}")

    # aktivitas 7 hari: BUY/close per hari + liveness
    perday = defaultdict(lambda: [0, 0])
    for r in rows:
        d = datetime.fromtimestamp(r["_ts"], WIB).strftime("%d/%m")
        if (r.get("event_kind") or "").upper() == "BUY":
            perday[d][0] += 1
        if (r.get("event_kind") or "").upper() in ("SELL", "EXIT"):
            perday[d][1] += 1
    p("-- 10 hari terakhir (BUY/close):")
    for d in sorted(perday)[-10:]:
        p(f"   {d}: BUY={perday[d][0]} SELL={perday[d][1]}")
    p(f"last row age: {(NOW - rows[-1]['_ts'])/3600:.1f} jam lalu")

probe_chain("SOLANA (trenches-solana)", REPO_SOL, use_sidecar=False, use_suspect_screen=False)
probe_chain("ROBINHOOD 4663 (trenches-playbook-bot)", REPO_RH, use_sidecar=True, use_suspect_screen=True)

open("D:/bots/_konsol_perf_rh_sol_2012.txt", "w", encoding="utf-8").write("\n".join(OUT))
print("written", len(OUT), "lines")
