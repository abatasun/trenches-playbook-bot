"""Rugcheck adapter — security layer kedua via api.rugcheck.xyz (keyless, gratis).

[K258 30/12] Disarankan audit ChatGPT (repo Felabs1/Rugcheck = web app, API
publiknya yang dipakai). Data-source isolation: hanya modul ini yang panggil
rugcheck API — machine tetap pure.

Field yang dipakai gate (machine._rugcheck_blocked):
  - risks[].level: "danger"/"crit" -> hard block (warn TIDAK — token sehat
    seperti BONK punya warn "Mutable metadata")
  - score_normalised > cfg.rugcheck_max_score -> block (0-100, tinggi = buruk)
  - mintAuthority / freezeAuthority tidak None -> block (bisa mint/freeze =
    vektor rug klasik)
  - transferFee.pct > cfg.rugcheck_max_transfer_fee_pct -> block (sell tax)
  - lpLockedPct < cfg.rugcheck_min_lp_locked_pct -> block (0 = off)

Fail-closed (sama dgn GMGN K257): query sukses tapi field kunci semua kosong
ATAU dict ditandai "error" -> gate machine BLOCK. HTTP gagal -> {"error": ...}
juga fail-closed. Layer nonaktif hanya via cfg.rugcheck_require_data=False
atau network != solana (dict None dari pemanggil).
"""
from __future__ import annotations

import json
import urllib.request
from dataclasses import dataclass, field

SUMMARY_URL = "https://api.rugcheck.xyz/v1/tokens/{mint}/report"


def _http_json(url: str, timeout: int = 20) -> dict:
    req = urllib.request.Request(
        url, headers={"User-Agent": "trenches-bot security gate", "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8", "replace"))


@dataclass
class RugcheckReport:
    """Hasil rugcheck — field inti saja, sisanya di raw (debugging)."""
    score_normalised: float | None = None
    lp_locked_pct: float | None = None
    mint_authority: str | None = None
    freeze_authority: str | None = None
    transfer_fee_pct: float | None = None
    risk_levels: list[str] = field(default_factory=list)
    raw: dict = field(default_factory=dict)

    def to_gate_dict(self) -> dict:
        """Bentuk dict utk MarketSnapshot.rugcheck (machine pure, tanpa import sini)."""
        return {
            "score_normalised": self.score_normalised,
            "lp_locked_pct": self.lp_locked_pct,
            "mint_authority": self.mint_authority,
            "freeze_authority": self.freeze_authority,
            "transfer_fee_pct": self.transfer_fee_pct,
            "risk_levels": list(self.risk_levels),
        }


def parse_report(payload: dict) -> RugcheckReport:
    """Parse respons /report — pure, testable tanpa HTTP."""
    def _f(v):
        try:
            return float(v) if v is not None else None
        except (TypeError, ValueError):
            return None

    tf = payload.get("transferFee") or {}
    risks = payload.get("risks") or []
    return RugcheckReport(
        score_normalised=_f(payload.get("score_normalised")),
        lp_locked_pct=_f(payload.get("lpLockedPct")),
        mint_authority=payload.get("mintAuthority"),
        freeze_authority=payload.get("freezeAuthority"),
        transfer_fee_pct=_f(tf.get("pct")) if isinstance(tf, dict) else None,
        risk_levels=[str(x.get("level", "")).lower() for x in risks if isinstance(x, dict)],
        raw=payload,
    )


def rugcheck_report(mint: str) -> RugcheckReport | None:
    """Ambil report rugcheck utk mint Solana.

    Returns None kalau HTTP gagal total (pemanggil memutuskan — live_paper
    mengubahnya jadi {"error": ...} supaya gate fail-closed).
    """
    try:
        payload = _http_json(SUMMARY_URL.format(mint=mint))
        return parse_report(payload)
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, OSError):
        return None
