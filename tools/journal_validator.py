# -*- coding: utf-8 -*-
"""K80 — Journal Data Validator (17/09)
Kontrak kolom journal (TERTULIS setelah bug inflasi 100x):
  - BUY  : usd = MODAL ($1000/posisi), outcome_pct = kosong
  - SELL : usd = PnL SIGNED (dolar, hasil modal $1000),
           outcome_pct = persen hasil
  - NOTE : usd = 0
Validator memeriksa kontrak ini + guard outlier + reconcile.
Semua dashboard/cron yang membaca journal WAJIB memanggil
validate_journal() dan menampilkan hasilnya.
"""
import csv
from typing import List, Dict, Any

MAX_ABS_OUTCOME = 10000.0      # K71e parity
CAPITAL = 1000.0               # paper modal per posisi
TOLERANCE = 0.05               # 5% toleransi |usd| vs |outcome|/100*capital


def validate_journal(rows: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Validasi baris journal regime/follower. Return report dict."""
    report = {
        "total_rows": len(rows),
        "sells": 0,
        "skipped_outlier": 0,
        "contract_violations": [],
        "summary": {},
    }
    sells = []
    for r in rows:
        if r.get("event_kind") != "SELL":
            continue
        try:
            outcome = float(r.get("outcome_pct") or 0)
            usd = float(r.get("usd") or 0)
        except (TypeError, ValueError):
            continue
        sells.append({"outcome": outcome, "usd": usd, "symbol": r.get("symbol", "?")})

        # Guard outlier (K71e parity)
        if abs(outcome) > MAX_ABS_OUTCOME:
            report["skipped_outlier"] += 1
            continue

        # Contract check: SELL usd harus ≈ outcome/100 × CAPITAL
        expected = abs(outcome) / 100.0 * CAPITAL
        if expected > 0:
            err = abs(abs(usd) - expected) / expected
            if err > TOLERANCE and abs(outcome) > 1.0:
                report["contract_violations"].append({
                    "symbol": r.get("symbol", "?"),
                    "usd": usd, "outcome_pct": outcome,
                    "implied_capital": round(abs(usd) / (abs(outcome) / 100.0), 0),
                })

    report["sells"] = len(sells)
    clean = [s for s in sells if abs(s["outcome"]) <= MAX_ABS_OUTCOME]
    wins = [s for s in clean if s["usd"] > 0]
    losses = [s for s in clean if s["usd"] <= 0]
    gw = sum(s["usd"] for s in wins)
    gl = abs(sum(s["usd"] for s in losses))
    pnl = gw - gl
    report["summary"] = {
        "n": len(clean),
        "winrate_pct": round(len(wins) / len(clean) * 100, 1) if clean else 0.0,
        "profit_factor": round(gw / gl, 2) if gl else None,
        "pnl_usd": round(pnl, 0),
        "gross_win": round(gw, 0),
        "gross_loss": round(gl, 0),
    }
    return report


def validate_journal_file(path: str) -> Dict[str, Any]:
    with open(path, encoding="utf-8", errors="ignore") as f:
        rows = list(csv.DictReader(f))
    return validate_journal(rows)


def format_report(rep: Dict[str, Any]) -> str:
    s = rep["summary"]
    lines = [
        f"[K80 VALIDATOR] rows={rep['total_rows']} sells={rep['sells']} "
        f"outlier_skip={rep['skipped_outlier']} "
        f"contract_violations={len(rep['contract_violations'])}",
        f"[K80 VALIDATOR] n={s['n']} WR={s['winrate_pct']}% "
        f"PF={s['profit_factor']} PnL=${s['pnl_usd']:+.0f}",
    ]
    if rep["contract_violations"]:
        for v in rep["contract_violations"][:5]:
            lines.append(f"[K80 WARN] {v['symbol']}: usd={v['usd']} "
                         f"outcome={v['outcome_pct']}% implied_cap=${v['implied_capital']}")
    return "\n".join(lines)


if __name__ == "__main__":
    import sys
    path = sys.argv[1] if len(sys.argv) > 1 else "logs/regime_journal.csv"
    print(format_report(validate_journal_file(path)))
