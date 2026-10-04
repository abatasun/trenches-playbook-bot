# -*- coding: utf-8 -*-
"""K94 (05/10) — watchdog starvasi lane D_MIGRATED (nempel di cycle engine).

LATAR: lane D nol entry 18 hari TANPA alarm. Akarnya `pool_created_ts` kosong
(Gecko 429 → fallback DexScreener tanpa created) → `age_s()=None` → `migrated`
tak pernah True. Fix K93 mengisi umurnya; K94 = jaringnya, supaya kelas
kegagalan yang sama tidak pernah lagi senyap.

Desain yang diuji di sini:
  • 0 proses/jadwal baru — fungsi murni yang dipanggil dari cycle engine.
  • starvasi = (0 BUY D dlm jendela & ADA kandidat umur>72j) ATAU cov < 50%.
  • rate-limit 1x/hari per episode; sehat → marker di-reset.
  • warmup (umur proses & jumlah cycle) supaya restart tidak langsung alarm.
  • fail-open: journal/marker rusak tidak boleh bikin exception.

Semua fixture deterministik: tanpa network, tanpa state produksi.
"""
import json
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

import regime.engine as engine

DAY = 86400.0
NOW = time.time()
READY_UP = engine.K94_WARMUP_S + 60          # sudah lewat warmup
CYCLES = engine.K94_MIN_CYCLE + 2            # sudah lewat ambang cycle
JHEAD = ("ts,token,symbol,regime,event_kind,price,usd,outcome_pct,msg\r\n")


def _state_dir(tmp: Path, created: dict) -> Path:
    """Bikin dir state: {token: pool_created_ts|None}."""
    d = tmp / "regime_state"
    d.mkdir(parents=True, exist_ok=True)
    for tok, cts in created.items():
        (d / f"{tok}.json").write_text(
            json.dumps({"token": tok, "pool_created_ts": cts,
                        "migrated": bool(cts and NOW - cts > 3 * DAY)}),
            encoding="utf-8")
    return d


def _journal(tmp: Path, rows) -> Path:
    """rows = [(ts, regime, event_kind)]."""
    p = tmp / "regime_journal.csv"
    body = "".join(
        f"{ts},{tok},{sym},{reg},{kind},0.0,0.0,,\r\n"
        for (ts, reg, kind), (tok, sym) in
        zip(rows, [("0xaa", "AAA")] * len(rows)))
    p.write_text(JHEAD + body, encoding="utf-8")
    return p


def _marker(tmp: Path, last_check=None, last_alert=None) -> Path:
    p = tmp / "k94.json"
    d = {}
    if last_check is not None:
        d["last_check"] = last_check
    if last_alert is not None:
        d["last_alert"] = last_alert
    if d:
        p.write_text(json.dumps(d), encoding="utf-8")
    return p


def _tick(tmp, *, tokens, created=None, rows=(), marker=None, cycle=CYCLES,
          uptime=READY_UP):
    """Jalankan satu tick K94 dgn fixture; return (teks_alert|None, list_tg)."""
    sent = []
    txt = engine._k94_tick(
        cycle, NOW - uptime,
        tokens=tokens,
        state_dir=_state_dir(tmp, created if created is not None else {}),
        journal=_journal(tmp, rows),
        marker=marker if marker is not None else _marker(tmp),
        tg=sent.append)
    return txt, sent


# ── 1. inti: D nol + ada kandidat umur>72j → ALERT ───────────────────────────
def test_alert_when_d_zero_and_candidates_exist(tmp_path):
    toks = ["0xa", "0xb", "0xc"]
    created = {t: NOW - 100 * DAY for t in toks}     # umur 100 hari → kandidat D
    # journal: BUY terakhir 20 hari lalu (di luar jendela 7 hari)
    txt, sent = _tick(tmp_path, tokens=toks, created=created,
                      rows=[(NOW - 20 * DAY, "D_MIGRATED", "BUY"),
                            (NOW - DAY, "C_POSTPUMP", "BUY")])
    assert txt is not None and len(sent) == 1
    assert "LANE D STARVASI" in txt
    assert "BUY D_MIGRATED 7 hari: 0" in txt
    assert "coverage pool_created_ts: 3/3" in txt
    assert "kandidat umur>72j (siap jadi D): 3" in txt


# ── 2. rate-limit: episode sama maks 1x/24 jam ──────────────────────────────
def test_no_repeat_same_episode_within_24h(tmp_path):
    toks = ["0xa"]
    created = {t: NOW - 100 * DAY for t in toks}
    mk = _marker(tmp_path, last_check=NOW - 1000, last_alert=NOW - 3600)
    txt, sent = _tick(tmp_path, tokens=toks, created=created, rows=[], marker=mk)
    assert txt is None and sent == []


# ── 3. sehat: ada BUY D dlm jendela & coverage 100% → senyap ────────────────
def test_no_alert_when_healthy(tmp_path):
    toks = ["0xa", "0xb"]
    created = {t: NOW - 100 * DAY for t in toks}
    txt, sent = _tick(tmp_path, tokens=toks, created=created,
                      rows=[(NOW - 2 * DAY, "D_MIGRATED", "BUY")])
    assert txt is None and sent == []


# ── 4. coverage jeblok walau ada BUY (regresi data) → tetap ALERT ───────────
def test_alert_when_coverage_low_despite_d_buy(tmp_path):
    toks = [f"0x{i}" for i in range(10)]
    created = {t: None for t in toks}                # 0% coverage
    txt, sent = _tick(tmp_path, tokens=toks, created=created,
                      rows=[(NOW - 2 * DAY, "D_MIGRATED", "BUY")])
    assert txt is not None and len(sent) == 1
    assert "coverage pool_created_ts: 0/10" in txt
    assert "BUY D_MIGRATED 7 hari: 1" in txt


# ── 5. warmup: proses baru restart tidak langsung alarm ─────────────────────
def test_warmup_blocks_evaluation(tmp_path):
    toks = ["0xa"]
    txt, sent = _tick(tmp_path, tokens=toks,
                      created={t: NOW - 100 * DAY for t in toks},
                      rows=[], uptime=60.0)
    assert txt is None and sent == []


# ── 6. ambang minimum cycle ─────────────────────────────────────────────────
def test_min_cycle_blocks_evaluation(tmp_path):
    toks = ["0xa"]
    txt, sent = _tick(tmp_path, tokens=toks,
                      created={t: NOW - 100 * DAY for t in toks},
                      rows=[], cycle=1)
    assert txt is None and sent == []


# ── 7. file state di luar universe TIDAK dihitung (anti alarm palsu) ────────
def test_states_outside_universe_not_counted(tmp_path):
    toks = ["0xa"]
    created = {"0xa": NOW - 100 * DAY,
               "0xzombie1": None, "0xzombie2": None}   # 257 warisan produksi
    txt, sent = _tick(tmp_path, tokens=toks, created=created,
                      rows=[(NOW - DAY, "D_MIGRATED", "BUY")])
    assert txt is None and sent == []                  # sehat: cov 1/1, bukan 1/3
    assert json.loads((tmp_path / "k94.json").read_text())["tot"] == 1


# ── 8. sehat → marker di-reset supaya episode berikutnya alert segera ───────
def test_healthy_resets_alert_marker(tmp_path):
    toks = ["0xa"]
    created = {t: NOW - 100 * DAY for t in toks}
    mk = _marker(tmp_path, last_check=NOW - 1000, last_alert=NOW - 3600)
    txt, _ = _tick(tmp_path, tokens=toks, created=created,
                   rows=[(NOW - DAY, "D_MIGRATED", "BUY")], marker=mk)
    assert txt is None
    assert json.loads(mk.read_text())["last_alert"] == 0.0


# ── 9. journal hilang → tidak crash, sisa sinyal tetap jalan ────────────────
def test_journal_missing_is_fail_safe(tmp_path):
    toks = ["0xa"]
    sent = []
    txt = engine._k94_tick(
        CYCLES, NOW - READY_UP, tokens=toks,
        state_dir=_state_dir(tmp_path, {t: NOW - 100 * DAY for t in toks}),
        journal=tmp_path / "tidak-ada.csv",
        marker=_marker(tmp_path), tg=sent.append)
    assert txt is not None and len(sent) == 1          # cand>0 & d_buy=0
    assert "terakhir >7 hari / tak ada" in txt


# ── 10. marker rusak → tetap alert (fail-open) ──────────────────────────────
def test_garbage_marker_recovered(tmp_path):
    toks = ["0xa"]
    mk = tmp_path / "k94.json"
    mk.write_text("{bukan json", encoding="utf-8")
    txt, sent = _tick(tmp_path, tokens=toks,
                      created={t: NOW - 100 * DAY for t in toks},
                      rows=[], marker=mk)
    assert txt is not None and len(sent) == 1
    assert json.loads(mk.read_text())["last_alert"] > 0     # marker ditulis sehat


# ── 11. universe kosong → tidak ada evaluasi ────────────────────────────────
def test_empty_universe_returns_none(tmp_path):
    txt, sent = _tick(tmp_path, tokens=[], created={}, rows=[])
    assert txt is None and sent == []


# ── 12. token muda (<72j) bukan kandidat → D nol tapi tidak alert ───────────
def test_young_tokens_are_not_candidates(tmp_path):
    toks = ["0xa", "0xb"]
    created = {t: NOW - 1 * DAY for t in toks}          # umur 1 hari
    txt, sent = _tick(tmp_path, tokens=toks, created=created, rows=[])
    assert txt is None and sent == []
