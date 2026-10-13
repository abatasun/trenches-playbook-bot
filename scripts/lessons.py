"""Lessons Ledger — memori belajar terstruktur untuk seluruh fleet.

Level 1: lessons.json per bot — insight terstruktur + bukti + status.
Level 2: retrospective mingguan — baca journal 7 hari, bandingkan keputusan
         vs outcome, tulis lesson baru, tandai lesson lama.

ATURAN:
- Read-only terhadap journal bot; tulis HANYA ke lessons.json.
- Tidak pernah mengubah parameter bot. Usulan perubahan = field "suggest",
  selalu butuh persetujuan user.
- Lesson punya status: ACTIVE / CONFIRMED / REFUTED / SUPERSEDED.
"""
from __future__ import annotations

import csv
import json
import time
from pathlib import Path

BASE = Path(r"D:\bots\eth-usdc-base-bot")
TRN = Path(r"D:\bots\trenches-playbook-bot")
LESSONS_DIR = TRN / "data" / "lessons"
LESSONS_DIR.mkdir(parents=True, exist_ok=True)


def _lessons_path(bot: str) -> Path:
    return LESSONS_DIR / f"{bot}.json"


def load_lessons(bot: str) -> dict:
    p = _lessons_path(bot)
    if p.exists():
        try:
            return json.loads(p.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {"bot": bot, "lessons": []}


def save_lessons(bot: str, data: dict) -> None:
    data["updated"] = time.strftime("%Y-%m-%d %H:%M")
    _lessons_path(bot).write_text(json.dumps(data, indent=1, ensure_ascii=False),
                                  encoding="utf-8")


def add_lesson(bot: str, text: str, evidence: str, source: str,
               status: str = "ACTIVE") -> None:
    """Tambah lesson baru (dedupe by text)."""
    data = load_lessons(bot)
    if any(l["text"] == text for l in data["lessons"]):
        return
    data["lessons"].append({
        "text": text,
        "evidence": evidence,
        "source": source,
        "status": status,
        "created": time.strftime("%Y-%m-%d"),
    })
    save_lessons(bot, data)


def summarize(bot: str) -> str:
    data = load_lessons(bot)
    lines = [f"Lessons {bot} ({len(data['lessons'])}):"]
    for l in data["lessons"]:
        if l["status"] != "SUPERSEDED":
            lines.append(f"  [{l['status']}] {l['text']}")
    return "\n".join(lines)


# ── Level 2: retrospective mingguan ──────────────────────────────

def _read_csv_rows(path: Path, days: int = 7) -> list[dict]:
    """Baca CSV journal, hanya baris `days` hari terakhir (kolom ts epoch detik)."""
    if not path.exists():
        return []
    cutoff = time.time() - days * 86400
    out = []
    try:
        for row in csv.DictReader(open(path, newline="", encoding="utf-8-sig",
                                       errors="ignore")):
            ts_raw = row.get("ts") or row.get("ts_utc") or "0"
            try:
                ts = float(ts_raw)
            except ValueError:
                try:
                    from datetime import datetime
                    ts = datetime.fromisoformat(ts_raw.replace("+00:00", "")).timestamp()
                except Exception:
                    continue
            if ts >= cutoff:
                out.append(row)
    except Exception:
        pass
    return out


def retrospective_weekly() -> str:
    """Bandingkan keputusan 7 hari vs outcome, hasilkan insight per bot."""
    report = ["📚 RETROSPECTIVE MINGGUAN (7 hari)", ""]
    now = time.time()

    # ── Swing: trade + hasil ──
    swing_rows = _read_csv_rows(BASE / "logs" / "swing_paper.csv", 7)
    if swing_rows:
        buys = [r for r in swing_rows if r.get("action") == "buy" or "BUY" in (r.get("kind") or "")]
        sells = [r for r in swing_rows if r.get("action") == "sell" or "SELL" in (r.get("kind") or "")]
        report.append(f"Swing: {len(buys)} buy / {len(sells)} sell dalam 7 hari")
        # lesson kandidat: pola RSI entry bila kolom tersedia
    else:
        report.append("Swing: tidak ada trade baru 7 hari (normal utk swing akumulasi)")

    # ── AR v2: trades + cut-loss effectiveness ──
    ar_rows = _read_csv_rows(BASE / "logs" / "asset_rotation_trades.csv", 7)
    if ar_rows:
        cl = [r for r in ar_rows if "CUT_LOSS" in (r.get("kind") or r.get("action") or "")]
        ro = [r for r in ar_rows if "ROTATE_OUT" in (r.get("kind") or r.get("action") or "")]
        report.append(f"AR v2: {len(ro)} rotate-out, {len(cl)} cut-loss dalam 7 hari")
        if cl:
            add_lesson("ar_v2",
                       f"Cut-loss terpicu {len(cl)}x minggu ini — periksa apakah aset yang sama terpicu berulang (pola SUI)",
                       f"{len(cl)} CUT_LOSS rows", "retrospective_weekly")
    else:
        report.append("AR v2: tidak ada trade 7 hari")

    # ── Trenches: trades + state transitions ──
    for net, jpath in [("SOL", TRN / "logs" / "live_journal.csv"),
                       ("RH", TRN / "logs" / "live_journal_robinhood.csv")]:
        rows = _read_csv_rows(jpath, 7)
        buys = [r for r in rows if "BUY" in (r.get("kind") or "")]
        sells = [r for r in rows if "SELL" in (r.get("kind") or "")]
        if buys or sells:
            report.append(f"Trenches {net}: {len(buys)} BUY / {len(sells)} SELL dalam 7 hari")
            # Jurnal trenches dulu ts=0 — timestamp tidak bisa dipercaya utk window
            # yang lama; sekarang fix sudah masuk, hitung hanya baris ts valid
            valid = [r for r in rows if (r.get("ts") or "0").replace(".0", "").isdigit()
                     and float(r.get("ts") or 0) > 1_000_000_000]
            if len(buys) > len(valid):
                add_lesson("trenches",
                           f"Journal {net}: {len(buys)-len(valid)} baris ts=0 (legacy sebelum fix) — evaluasi pakai baris ts valid saja",
                           f"{len(valid)}/{len(buys)} ts valid", "retrospective_weekly")
        else:
            report.append(f"Trenches {net}: tidak ada trade 7 hari")

    # ── LP Yield ──
    lp_path = TRN / "logs" / "lp_yield_journal.csv"
    lp_rows = _read_csv_rows(lp_path, 7)
    if lp_rows:
        ticks = [r for r in lp_rows if r.get("kind") == "TICK"]
        rebal = [r for r in lp_rows if "rebalance" in (r.get("msg") or "").lower()]
        fees = sum(float(r.get("fee_period") or 0) for r in lp_rows)
        ils = sum(float(r.get("il_period") or 0) for r in lp_rows)
        report.append(f"LP Yield: {len(ticks)} tick, {len(rebal)} rebalance, "
                      f"fee ${fees:.2f}, IL ${ils:.2f} (7 hari)")
        if rebal:
            add_lesson("lp_yield",
                       f"Rebalance {len(rebal)}x dalam 7 hari — harga keluar range ±20% sering; pertimbangkan range lebih lebar kalau biaya rebalance makan fee",
                       f"{len(rebal)} rebalances", "retrospective_weekly")
        if fees > 0 and ils > fees * 3:
            add_lesson("lp_yield",
                       f"IL (${ils:.2f}) jauh melebihi fee (${fees:.2f}) minggu ini — LP makin merugi vs HODL",
                       f"fee ${fees:.2f} vs IL ${ils:.2f}", "retrospective_weekly")

    # ── Regime (lane paling aktif; ditambahkan 12/10 — modul ini buta ke sini
    #    selama 6 minggu padahal satu-satunya journal yang tumbuh) ──
    reg_j = TRN / "logs" / "regime_journal.csv"
    if reg_j.exists():
        try:
            import sys as _sys
            _tp = str(TRN / "tools")
            if _tp not in _sys.path:
                _sys.path.insert(0, _tp)
            import pnl_net as _pn                      # sumber tunggal: sidecar + biaya
            from journal_sidecar import load_corrections, usd_real
            _corr = load_corrections()
            _rows = _read_csv_rows(reg_j, 7)
            _sells = [r for r in _rows if (r.get("event_kind") or "") == "SELL"
                      and (r.get("outcome_pct") or "").strip()
                      and abs(float(r.get("outcome_pct") or 0)) <= 10000.0]
            _all = _pn.scan(str(reg_j))
            if _sells:
                _gross = _net = 0.0
                _fb = 0
                for r in _sells:
                    _u = float(usd_real(_corr, r.get("ts"), r.get("token") or "",
                                        float(r.get("usd") or 0)))
                    _cp, _is_fb = _pn.cost_pct_of(r)
                    _fb += 1 if _is_fb else 0
                    _gross += _u
                    _net += _pn.net_of(_u, _cp)
                report.append(
                    f"Regime: {len(_sells)} SELL 7 hari | bruto ${_gross:+.2f} | "
                    f"NET ${_net:+.2f} | tanpa kolom biaya {_fb}/{len(_sells)}")
                report.append(
                    f"Regime all-time: n={_all['n']} NETO ${_all['net']:+.2f} "
                    f"(fallback {_all['n_fallback']}, cacat {_all['n_degenerate']})")
                if _fb and (_fb >= 3 or _fb / len(_sells) > 0.10):
                    add_lesson("regime",
                               f"Data-integrity biaya: {_fb}/{len(_sells)} SELL 7 hari tanpa "
                               f"entry_cost_pct/exit_cost_pct → NET dipaksa fallback 3,5% "
                               f"(NET jadi terlalu optimis). Cek jalur exit yang melewati blok biaya.",
                               f"{_fb}/{len(_sells)} baris kosong; all-time fallback "
                               f"{_all['n_fallback']}/{_all['n']}", "retrospective_weekly")
                if _net < 0:
                    add_lesson("regime",
                               f"NET lane regime 7 hari negatif (${_net:+.2f} dari {len(_sells)} SELL) — "
                               f"cek biaya all-in: biaya tinggi menggerus edge, bukan cuma rasio win",
                               f"bruto ${_gross:+.2f} vs NET ${_net:+.2f} (n={len(_sells)})",
                               "retrospective_weekly")
            else:
                report.append(f"Regime: tidak ada SELL 7 hari (all-time n={_all['n']}, "
                              f"NETO ${_all['net']:+.2f})")
        except Exception as _e:                       # jangan bikin lane lain gagal
            report.append(f"Regime: gagal dibaca ({type(_e).__name__}: {str(_e)[:60]})")

    # ── Breakout: pastikan tetap paused bila tak ada journal ──
    br = _read_csv_rows(BASE / "logs" / "breakout_journal.csv", 7) if (BASE / "logs" / "breakout_journal.csv").exists() else []
    if not br:
        report.append("Breakout: tetap paused (tidak ada journal — belum evaluable)")

    report.append("")
    report.append("Lesson ledger: " + str(list(LESSONS_DIR.glob("*.json")) or "(kosong — belum ada insight baru minggu ini)"))
    return "\n".join(report)


if __name__ == "__main__":
    print(retrospective_weekly())
