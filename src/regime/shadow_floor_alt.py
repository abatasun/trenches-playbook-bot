# -*- coding: utf-8 -*-
"""SHADOW-FLOOR-ALT (K147, 06/11) — bayangan kandidat yang K122 blokir tapi
lolos setup alternatif operator: mcap>=100k & LIQ>=50k (asli, bukan aproksimasi).

Latar (sesi 06/11, hipotesis operator "liquidity sebagai patokan, bukan mcap"):
  * Historis pra-floor (liq diaproksimasi K33-terbalik dari ec): mcap<500k &
    liq>=50k → PF 1,90 +$6.489 (n=71); mc 100-500k & liq>=50k +vr+fomo →
    PF 1,59 +$2.449. TAPI sejak floor 500k live (25/10), jurnal NOL trade di
    band itu → OOS alternatif tidak bisa dibuktikan dari data riil (sensor
    data oleh floor itu sendiri).
  * Jalur sah = FORWARD: tiap kandidat BUY yang K122 blokir (mcap<500k) tetap
    dicatat bila lolos setup alternatif; price-path 48j dilacak di sini
    (verdict WIN/DEAD/FLAT ala radar 001) — tidak perlu join jurnal karena
    kandidat tidak pernah dieksekusi.

Kontrak keselamatan (sama dgn shadow_bvr_blocked.py K144):
  * LOG-ONLY, NOL GATE — TIDAK mengubah keputusan trading; hanya append JSONL
    ke logs/regime_shadow_floor_alt.jsonl. Tidak menyentuh state/jurnal/posisi.
  * Fail-open: semua error ditelan (return None) — loop trading tak terganggu.
  * Liq asli dibaca dari st.liquidity_usd (diisi pipeline on-chain shadow C3 /
    fetcher), BUKAN aproksimasi ec.
  * Rollback: cfg.shadow_floor_alt_enabled=False + restart (1 flag).

Baris JSONL:
  event=BLOCKED_ALT (kandidat lolos setup alt): ts, iso, token16, symbol,
    regime, mcap_usd, liquidity_usd, vr, holders_delta, entry_px, n_bars.
  event=VERDICT: token16, verdict WIN/DEAD/FLAT, peak_pct, end_pct (48j).
Vonis: WIN jika peak >= +50% dari px blok; DEAD jika end <= -30%; else FLAT
(konsisten dgn radar 001: WIN_PCT 50, DEAD_PCT -30).
"""
from __future__ import annotations

import json
import os
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PATH = ROOT / "logs" / "regime_shadow_floor_alt.jsonl"

MCAP_MIN = 100_000.0     # setup operator: mcap >= 100k
LIQ_MIN = 50_000.0       # garis data 06/11: liq >= 50k (bukan 20k - lihat analisa)
TRACK_S = 48 * 3600      # lacak 48 jam
WIN_PCT = 50.0
DEAD_PCT = -30.0

# [K188d 27/11] Band per-network — di-PRE-REGISTER sebelum data Solana dilihat.
# Alasan: pool Solana (graduan pump) hidup di mcap 20-300k / liq 5-40k, jadi band
# RH (mc>=100k & liq>=50k) praktis tak pernah kena → instrumen forward buta.
# RH TIDAK berubah sedikit pun (band robinhood = nilai lama).
FLOOR_USD = 500_000.0
BANDS = {
    "robinhood": {"mcap_min": MCAP_MIN, "liq_min": LIQ_MIN},
    "solana": {"mcap_min": 20_000.0, "liq_min": 10_000.0},
}

# state in-memory: token16 -> dict(px, ts, peak_px, peak_ts, last_px, mcap, liq, verdict)
TRACK: dict = {}
TRACK_MAX = 512

# [K192 28/11] TRACK persist ke disk — verdict tidak hilang lagi saat restart engine.
# Latar: 15 kandidat 08-24/11 → 0 VERDICT (TRACK in-memory terhapus oleh restart
# K187b 25/11 + K189/K190 27-28/11); rekonstruksi manual dari bar 4h memberi
# 1 WIN / 3 DEAD / 10 FLAT — instrumen jalan tapi amnesia. Fix: simpan TRACK
# tiap perubahan ke logs/regime_shadow_floor_track.json (atomic tmp+replace),
# load saat import. Fail-open: gagal load/save tak pernah raise.
TRACK_PATH = ROOT / "logs" / "regime_shadow_floor_track.json"


def _track_load() -> None:
    try:
        if TRACK_PATH.exists():
            d = json.loads(TRACK_PATH.read_text(encoding="utf-8"))
            if isinstance(d, dict):
                TRACK.update(d)
    except Exception:
        pass  # fail-open: mulai kosong, kandidat lama dibiarkan (tak fatal)


def _track_save() -> None:
    try:
        tmp = TRACK_PATH.with_suffix(".json.tmp")
        tmp.write_text(json.dumps(TRACK, ensure_ascii=False), encoding="utf-8")
        os.replace(tmp, TRACK_PATH)
    except Exception:
        pass  # fail-open: verdict in-memory tetap jalan; file lama dipertahankan


_track_load()


def _f(x):
    try:
        v = float(x)
        return v if v == v else None  # tolak NaN
    except Exception:
        return None


def _append(row: dict) -> None:
    with PATH.open("a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")


def _verdict(tk: dict, now: float) -> str | None:
    px0 = tk["px"]
    if not px0 or px0 <= 0:
        return "SKIP"
    peak_pct = (tk["peak_px"] / px0 - 1.0) * 100.0
    end_pct = (tk["last_px"] / px0 - 1.0) * 100.0
    if peak_pct >= WIN_PCT:
        return "WIN"
    if end_pct <= DEAD_PCT:
        return "DEAD"
    if now - tk["ts"] >= TRACK_S:
        return "FLAT"
    return None


def observe_blocked_alt(cfg, st, token16: str, symbol: str, regime: str,
                        vr, holders_delta, msg: str = "",
                        ev_price=None, ts: float | None = None) -> dict | None:
    """Catat kandidat yang K122 blokir TAPI lolos setup alt (mc>=100k & liq>=50k).

    Dipanggil HANYA bila ev NOTE berasal dari floor gate (mcap<floor). Aman:
    tak pernah raise. Return row bila tercatat (utk test), None selainnya.
    """
    try:
        if not getattr(cfg, "shadow_floor_alt_enabled", False):
            return None
        now = float(ts if ts is not None else time.time())

        # 1) update pelacakan harga kandidat lama (price-path 48j)
        _tick_prices(st, token16, now)

        # 2) kandidat baru: mcap harus DI BAWAH floor utk relevan (kalau >=floor
        #    berarti bukan kasus floor), dan lolos setup alt
        mcap = _f(getattr(st, "mcap_usd", None))
        liq = _f(getattr(st, "liquidity_usd", None))
        px = _f(ev_price) or 0.0
        net = str(getattr(cfg, "network", "robinhood") or "robinhood")
        band = BANDS.get(net) or BANDS["robinhood"]
        if mcap is None or mcap >= FLOOR_USD:
            return None
        if mcap < band["mcap_min"] or liq is None or liq < band["liq_min"]:
            return None
        if px <= 0:
            return None
        if token16 in TRACK:
            return None  # sudah dilacak

        row = {
            "event": "BLOCKED_ALT", "ts": round(now, 1),
            "iso": time.strftime("%d/%m %H:%M:%S", time.localtime(now)),
            "token16": str(token16), "symbol": str(symbol or ""),
            "regime": str(regime or ""), "mcap_usd": mcap, "liquidity_usd": liq,
            "vr": _f(vr), "holders_delta": _f(holders_delta),
            "entry_px": px, "msg": str(msg or "")[:90],
            "n_bars": len(getattr(st, "bars_4h", None) or []),
            "network": net, "band_mcap_min": band["mcap_min"],
            "band_liq_min": band["liq_min"],
        }
        _append(row)
        TRACK[token16] = {"px": px, "ts": now, "peak_px": px, "peak_ts": now,
                          "last_px": px, "mcap": mcap, "liq": liq, "verdict": None}
        if len(TRACK) > TRACK_MAX:
            TRACK.clear()
        _track_save()  # [K192] persist — kandidat baru
        return row
    except Exception:
        return None


def _tick_prices(st, token16: str, now: float) -> None:
    """Update price-path kandidat terlacak dari st (px live saat cycle berjalan).

    Sumber px: st.last_px (diisi loop utama utk token tracked) / bars_4h terakhir.
    Vonis sekali per token (konsisten radar 001).
    """
    try:
        tk = TRACK.get(str(token16))
        if tk is None or tk.get("verdict"):
            return
        px = None
        lp = _f(getattr(st, "last_px", None))
        if lp:
            px = lp
        else:
            bars = getattr(st, "bars_4h", None) or []
            if bars:
                # [K178-fix 15/11] kolom close = indeks 4 (format bar [ts,o,h,l,c,vol]).
                # Sebelumnya [5] = VOLUME → peak verdict jadi vol/px (kasus 0xedb515
                # WIN +18,1 miliar % = vol $178 ÷ entry 0,00098 — mustahil).
                px = _f(bars[-1][4])  # close bar terakhir
        if not px:
            return
        if px > tk["peak_px"]:
            tk["peak_px"] = px
            tk["peak_ts"] = now
        tk["last_px"] = px
        v = _verdict(tk, now)
        if v:
            tk["verdict"] = v
            px0 = tk["px"]
            _append({
                "event": "VERDICT", "ts": round(now, 1),
                "iso": time.strftime("%d/%m %H:%M:%S", time.localtime(now)),
                "token16": str(token16), "verdict": v,
                "peak_pct": round((tk["peak_px"] / px0 - 1.0) * 100.0, 1),
                "end_pct": round((tk["last_px"] / px0 - 1.0) * 100.0, 1),
                "mcap_usd": tk["mcap"], "liquidity_usd": tk["liq"],
            })
            _track_save()  # [K192] persist — verdict tercatat
    except Exception:
        return


def report() -> dict:
    """Ringkasan kohort terlacak (utk alat laporan/manual)."""
    out = {"tracked": len(TRACK), "verdicts": {}}
    for tk in TRACK.values():
        v = tk.get("verdict") or "PENDING"
        out["verdicts"][v] = out["verdicts"].get(v, 0) + 1
    return out


def _load_state_prefix(tok: str):
    """[K192] Fallback: state file pakai alamat 40-char, TRACK pakai token16 14-char."""
    try:
        from .state import load_token_state, STATE_DIR
        st = load_token_state(tok)
        if st is not None:
            return st
        import glob as _g
        hits = _g.glob(str(STATE_DIR / (str(tok) + "*.json")))
        if hits:
            return load_token_state(Path(hits[0]).stem)
    except Exception:
        return None
    return None


def reconcile(st_map) -> int:
    """[K192 28/11] Rekonstruksi verdict kandidat yang hilang oleh restart.

    st_map: callable(token16) -> TokenState | None. Bila callable mengembalikan
    None (state file pakai alamat 40-char sedangkan TRACK pakai token16 14-char),
    fallback prefix-glob di STATE_DIR (pola sama dgn load_token_state).
    Untuk tiap kandidat belum-verdict: hitung ulang peak/end dari bars_4h dalam
    window [ts, ts+48j], vonis dgn rule yang SAMA (fixed-forward), tulis VERDICT
    + tandai verdict (jangan dobel saat engine live). Hasil bar-4h = lower-bound
    WIN (bar lebih kasar dari tick). Return jumlah verdict baru. Fail-open.
    """
    try:
        n = 0
        for tok, tk in list(TRACK.items()):
            if tk.get("verdict"):
                continue
            try:
                st = st_map(tok)
                if st is None:
                    st = _load_state_prefix(tok)
                if st is None:
                    continue
                bars = getattr(st, "bars_4h", None) or []
                win = [b for b in bars if tk["ts"] <= b[0] <= tk["ts"] + TRACK_S]
                if not win:
                    continue
                px0 = tk["px"]
                if not px0 or px0 <= 0:
                    tk["verdict"] = "SKIP"
                    n += 1
                    _track_save()
                    continue
                peak = max(max(b[2], b[4]) for b in win)
                end = win[-1][4]
                peak_pct = (peak / px0 - 1.0) * 100.0
                end_pct = (end / px0 - 1.0) * 100.0
                if peak_pct >= WIN_PCT:
                    v = "WIN"
                elif end_pct <= DEAD_PCT:
                    v = "DEAD"
                elif tk["ts"] + TRACK_S <= time.time():
                    v = "FLAT"
                else:
                    continue  # window belum selesai → biarkan live-track lanjut
                tk["verdict"] = v
                tk["last_px"] = end
                tk["peak_px"] = max(tk.get("peak_px") or px0, peak)
                _append({
                    "event": "VERDICT", "ts": round(time.time(), 1),
                    "iso": time.strftime("%d/%m %H:%M:%S", time.localtime()),
                    "token16": str(tok), "verdict": v,
                    "peak_pct": round(peak_pct, 1), "end_pct": round(end_pct, 1),
                    "mcap_usd": tk.get("mcap"), "liquidity_usd": tk.get("liq"),
                    "reconciled": True,  # penanda rekonstruksi (bukan live-tick)
                })
                n += 1
                _track_save()
            except Exception:
                continue
        return n
    except Exception:
        return 0
