# -*- coding: utf-8 -*-
"""D1 — SHADOW LATENCY REPORT (read-only). Audit nilai latensi deteksi exit.

Baca logs/shadow_latency_probe.jsonl (dari shadow_latency_probe.py) →
  * validasi proksi harga: median |live_pct - bar_pct|
  * per TAG exit: n, avg fill%, avg breach% (live-check), avg delta pp,
    median latency (menit), counterfactual $ (10 x breach_pct, krn usd=1000xpct/100)
  * split OOS per bulan
Plus blok RETRO (jurnal, tanpa probe): trailing 15% (bar) vs K85 (live) dll.

Pakai: python tools/shadow_latency_report.py [--min-n 3]
Exit code 1 bila proksi gagal validasi (median dev > 3 pp).
"""
from __future__ import annotations
import argparse, csv, json, os, re, statistics as st, time, datetime as dt, collections as C

ROOT = os.environ.get("REGIME_ROOT") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROBE = os.environ.get("SHADOW_PROBE_PATH") or os.path.join(ROOT, "logs", "shadow_latency_probe.jsonl")
JOURNAL = os.environ.get("SHADOW_JOURNAL") or os.path.join(ROOT, "logs", "regime_journal.csv")


def load_probe():
    if not os.path.exists(PROBE):
        return []
    out = []
    with open(PROBE, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if line:
                try:
                    out.append(json.loads(line))
                except json.JSONDecodeError:
                    continue
    return out


def month(ts):
    return dt.datetime.fromtimestamp(float(ts)).strftime("%Y-%m")


STALL_MIN = float(os.environ.get("SHADOW_STALL_MIN", "30"))


def liveness(probes, now=None):
    """Coverage probe: apakah recorder masih hidup? (murni, tanpa I/O -> bisa dites)

    Return dict: last_ts, age_min, n_sweeps, span_h, per_day {tgl: n}, stalled(bool).
    """
    ts = sorted(r["ts"] for r in probes if r.get("ts"))
    if not ts:
        return None
    age = ((now if now is not None else time.time()) - ts[-1]) / 60.0
    per_day = C.Counter(dt.datetime.fromtimestamp(t).strftime("%Y-%m-%d") for t in ts)
    return {"last_ts": ts[-1], "age_min": age, "n_sweeps": len(set(ts)), "n_rows": len(ts),
            "span_h": (ts[-1] - ts[0]) / 3600.0 if len(ts) > 1 else 0.0,
            "per_day": dict(sorted(per_day.items())), "stalled": age > STALL_MIN}


def _excluded():
    """data_row yang dikarantina sidecar (unit-mismatch/phantom) -> jangan dihitung."""
    p = os.environ.get("SHADOW_CORRECTIONS") or os.path.join(ROOT, "logs", "regime_journal_corrections.csv")
    ex = set()
    try:
        with open(p, encoding="utf-8-sig", newline="") as fh:
            rd = csv.DictReader(fh)
            cols = [c for c in (rd.fieldnames or []) if c]
            key = next((c for c in cols if "row" in c.lower()), (cols[0] if cols else None))
            for r in rd:
                try:
                    ex.add(int(float(r.get(key))))
                except (TypeError, ValueError):
                    continue
    except FileNotFoundError:
        return set()
    return ex


def retro():
    """Mekanisme exit di jurnal (fill-based), SIDECAR-AWARE: bar-based vs live-check (K85)."""
    fl = lambda s: float(s) if s not in (None, "") else None  # noqa: E731
    agg = C.defaultdict(list)
    try:
        rows = list(csv.DictReader(open(JOURNAL, encoding="utf-8-sig")))
    except FileNotFoundError:
        return [], 0, 0
    ex = _excluded()
    skipped = 0
    for i, r in enumerate(rows):
        if i in ex:
            skipped += 1
            continue
        if not (r.get("event_kind") or "").upper().startswith("SELL"):
            continue
        p = fl(r.get("outcome_pct"))
        if p is None:
            continue
        tag = re.sub(r"^\s*\[[^\]]*\]\s*", "", r.get("msg") or "").split("(")[0].strip()[:22]
        agg[tag].append(p)
    out = []
    for tag, v in sorted(agg.items(), key=lambda kv: sum(kv[1])):
        if len(v) < 3:
            continue
        tot = 10 * sum(v)  # usd = 1000 x pct/100
        out.append((tag, len(v), tot, tot / len(v), sum(v) / len(v),
                    100 * sum(1 for x in v if x > 0) / len(v)))
    return out, len(ex), skipped


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--min-n", type=int, default=1)
    a = ap.parse_args(argv)
    data = load_probe()
    probes = [r for r in data if r.get("event") == "probe"]
    closes = [r for r in data if r.get("event") == "close"]
    n_sus = sum(1 for c in closes if c.get("suspect"))
    closes_ok = [c for c in closes if not c.get("suspect")]
    print(f"probe rows={len(probes)} · close rows={len(closes)} · file={PROBE}")
    if n_sus:
        print(f"⚠ {n_sus} close SUSPECT (harga exit junk / unit-mismatch) DIABAIKAN "
              f"dari statistik Δ pp — delta harga ditekan, latensi tetap dihitung")
    if not data:
        print("BELUM ADA DATA — jalankan: python tools/shadow_latency_probe.py --once (atau tunggu cron)")
        return 0
    lv = liveness(probes)
    if lv:
        print(f"LIVENESS: {lv['n_sweeps']} sweep unik ({lv['n_rows']} baris) · span {lv['span_h']:.1f} jam · "
              f"terakhir {dt.datetime.fromtimestamp(lv['last_ts']):%Y-%m-%d %H:%M} ({lv['age_min']:.0f} mnt lalu)")
        print("  sweep/hari: " + ", ".join(f"{d}={n}" for d, n in lv["per_day"].items()))
        print("  STATUS: " + ("⚠️ PROBE STALLED — recorder mati/terhenti" if lv["stalled"]
                              else "OK — recorder hidup") + "  (target 288 sweep/hari, cron */5)")
    dev = [abs(r["dev_pp"]) for r in probes if r.get("dev_pp") is not None]
    if dev:
        med = st.median(dev)
        print(f"validasi proksi harga (mcap vs bar_c): median |dev| = {med:.2f} pp · n={len(dev)} "
              f"· p90={sorted(dev)[int(0.9 * len(dev))]:.2f} pp")
    else:
        med, print_ = None, None
    if not closes_ok:
        n_cut = sum(r.get("would_cut", 0) for r in probes)
        print(f"belum ada penutupan di window probe · sweep would_cut={n_cut} "
              f"(counterfactual terisi saat engine exit)")
    else:
        print(f"\n{'tag exit':24s} {'n':>3s} {'avg fill%':>9s} {'avg breach%':>11s} {'Δ pp':>7s} {'lat med':>8s} {'Σ$ cf':>9s}")
        g = C.defaultdict(list)
        for c in closes_ok:
            if c.get("cut_breach_pct") is None:
                continue
            g[(c.get("tag") or "?")[:24]].append((c["fill_pct"], c["cut_breach_pct"],
                                                  c.get("cut_delta_pp"), c.get("cut_latency_min")))
        for tag, v in sorted(g.items(), key=lambda kv: sum(x[2] or 0 for x in kv[1])):
            if len(v) < a.min_n:
                continue
            fill = st.mean(x[0] for x in v)
            br = st.mean(x[1] for x in v)
            dl = st.mean(x[2] for x in v if x[2] is not None)
            lat = [x[3] for x in v if x[3] is not None]
            print(f"{tag:24s} {len(v):3d} {fill:9.1f} {br:11.1f} {dl:7.1f} "
                  f"{(st.median(lat) if lat else 0):7.0f}m {10 * (fill - br):9.0f}")
        print("\nΔ pp negatif = fill terjual LEBIH MURAH dari level live-check "
              "(= kerugian krn deteksi telat). Σ$ cf = 10 x (fill - breach).")
        for m in sorted({month(c["exit_ts"]) for c in closes_ok if c.get("exit_ts")}):
            sub = [c for c in closes_ok if c.get("exit_ts") and month(c["exit_ts"]) == m
                   and c.get("cut_breach_pct") is not None]
            if sub:
                print(f"  OOS {m}: n={len(sub)} Δpp={st.mean(c['cut_delta_pp'] for c in sub):.1f} "
                      f"Σ$ cf={sum(10 * (c['fill_pct'] - c['cut_breach_pct']) for c in sub):.0f}")
    print("\n== RETRO (jurnal, sidecar-aware): mekanisme exit, fill-based ==")
    print(f"{'tag':24s} {'n':>4s} {'Σ$':>9s} {'avg$':>7s} {'avg%':>7s} {'win%':>5s}")
    rret, nex, nskip = retro()
    for tag, n, tot, avgu, avgp, w in rret:
        print(f"{tag:24s} {n:4d} {tot:9.0f} {avgu:7.1f} {avgp:7.1f} {w:5.0f}")
    print(f"sidecar: {nex} baris dikarantina ({nskip} SELL ber-outcome) -> TIDAK dihitung")
    if med is not None and med > 3.0:
        return 1
    if lv and lv["stalled"]:
        return 2          # recorder mati -> cron kirim alert (bukan digest normal)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
