# -*- coding: utf-8 -*-
"""k218_entry_report.py — laporan A/B shadow K218 (share ChatGPT 6b0e06ac).

Sumber: logs/regime_gpt_entry.jsonl (event would_buy / pair) — SOL + RH
digabung ATAU satu repo. Laporan keputusan (spec §10-11, log-only):
  * per engine (a/b): n would-buy, n pair, median/mean fwd_ret NET 0.9%,
    PF pasangan (gross win / gross loss), WR.
  * matched: engine A & B would-buy di token yang SAMA dalam 30 menit
    (spec: perbandingan 5 vs 8 indikator di sinyal yang sama).
  * stage census: distribusi fase (B/C) per engine.
CLI:
  python tools/k218_entry_report.py                 # repo ini
  python tools/k218_entry_report.py --both         # gabung SOL + RH
Log-only read-only; TIDAK menulis apa pun. Fail-soft.
"""
from __future__ import annotations

import argparse
import json
import statistics
from pathlib import Path

REPOS = {
    "RH": Path(r"D:/bots/trenches-playbook-bot"),
    "SOL": Path(r"D:/bots/trenches-solana"),
}
WINDOW_MATCH_S = 30 * 60.0


def _load(repo: Path) -> list:
    p = repo / "logs" / "regime_gpt_entry.jsonl"
    rows: list = []
    try:
        if not p.exists():
            return rows
        for line in p.read_text(encoding="utf-8", errors="replace").splitlines():
            try:
                r = json.loads(line)
                if isinstance(r, dict) and r.get("event") in ("would_buy", "pair", "stage"):
                    r["_repo"] = repo.name
                    rows.append(r)
            except Exception:
                continue
    except Exception:
        pass
    return rows


def _pf_wrs(rets: list) -> dict:
    """PF + WR dari list fwd_ret_pct (pasangan NET)."""
    wins = [r for r in rets if r > 0]
    losses = [r for r in rets if r <= 0]
    gp = sum(wins)
    gl = abs(sum(losses))
    pf = round(gp / gl, 2) if gl > 0 else (None if gp == 0 else float("inf"))
    return {
        "n": len(rets),
        "wr_pct": round(100.0 * len(wins) / len(rets), 1) if rets else None,
        "pf": pf,
        "sum_net_pct": round(sum(rets), 2),
        "median_net_pct": round(statistics.median(rets), 2) if rets else None,
        "mean_net_pct": round(statistics.fmean(rets), 2) if rets else None,
    }


def _report(rows: list, label: str) -> str:
    out = [f"\n=== {label} ==="]
    wb = [r for r in rows if r.get("event") == "would_buy"]
    pr = [r for r in rows if r.get("event") == "pair"]
    if not wb:
        out.append("  (belum ada would-buy — shadow terpasang, nol sinyal lolos threshold)")
        return "\n".join(out)
    out.append(f"  would-buy: {len(wb)} | pair: {len(pr)} | stage rows: "
               f"{len([r for r in rows if r.get('event') == 'stage'])}")
    # census stage
    stg: dict = {}
    for r in rows:
        if r.get("event") == "stage":
            k = (r.get("engine") or "?", r.get("stage") or "?")
            stg[k] = stg.get(k, 0) + 1
    for (eng, s), n in sorted(stg.items()):
        out.append(f"    stage {s.upper()} [{eng.upper()}]: {n}")
    # per engine
    rets_by: dict = {}
    for eng in ("a", "b"):
        e_wb = [r for r in wb if r.get("engine") == eng]
        e_pr = [r for r in pr if r.get("engine") == eng]
        rets = [float(r["fwd_ret_pct"]) for r in e_pr
                if r.get("fwd_ret_pct") is not None]
        rets_by[eng] = rets
        st = _pf_wrs(rets)
        covs = [float(r["cov"]) for r in e_wb if r.get("cov") is not None]
        scores = [float(r["score"]) for r in e_wb if r.get("score") is not None]
        out.append(f"  ENGINE {eng.upper()} ({'5 ind' if eng == 'a' else '8 ind'}): "
                   f"would-buy n={len(e_wb)}")
        if scores:
            out.append(f"    skor median {statistics.median(scores):.0f} | "
                       f"cov median {statistics.median(covs):.2f}" if covs else
                       f"    skor median {statistics.median(scores):.0f}")
        out.append(f"    pair n={st['n']} | WR {st['wr_pct']}% | PF {st['pf']} | "
                   f"Σ net {st['sum_net_pct']}pp | med {st['median_net_pct']}pp")
    # matched A∩B (sama token ±30 menit)
    try:
        matched: dict = {}
        for r in wb:
            matched.setdefault(str(r.get("token16") or ""), []).append(r)
        m_n = 0
        m_ret = {"a": [], "b": []}
        pr_by: dict = {}
        for r in pr:
            pr_by.setdefault((str(r.get("token16") or ""), r.get("engine")), []).append(r)
        for tok, lst in matched.items():
            engs = {r.get("engine") for r in lst}
            if not {"a", "b"} <= engs:
                continue
            ta = min(float(r["ts"]) for r in lst if r.get("engine") == "a")
            tb = min(float(r["ts"]) for r in lst if r.get("engine") == "b")
            if abs(ta - tb) > WINDOW_MATCH_S:
                continue
            m_n += 1
            for eng in ("a", "b"):
                pp = pr_by.get((tok, eng)) or []
                rets = [float(x["fwd_ret_pct"]) for x in pp
                        if x.get("fwd_ret_pct") is not None]
                if rets:
                    m_ret[eng].append(rets[0])
        out.append(f"  MATCHED A∩B (±30m): {m_n} token")
        if m_n:
            for eng in ("a", "b"):
                st = _pf_wrs(m_ret[eng])
                out.append(f"    {eng.upper()}: n={st['n']} WR {st['wr_pct']}% "
                           f"PF {st['pf']} Σ {st['sum_net_pct']}pp")
    except Exception:
        pass
    return "\n".join(out)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--both", action="store_true",
                    help="gabungkan SOL + RH")
    args = ap.parse_args()
    here = Path(__file__).resolve().parents[1]
    rows = _load(here)
    print(_report(rows, f"{here.name} (repo ini)"))
    if args.both:
        other = REPOS["SOL"] if here.name != "trenches-solana" else REPOS["RH"]
        rows2 = _load(other)
        print(_report(rows2, f"{other.name}"))
        print(_report(rows + rows2, "GABUNGAN SOL+RH"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
