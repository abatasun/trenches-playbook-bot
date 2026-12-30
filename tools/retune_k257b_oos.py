# -*- coding: utf-8 -*-
"""K257b — VONIS OOS (dijalankan SEKALI, kriteria terkunci di prereg).

Kriteria (docs/preregister_k257_retune_3012.md):
1. total_net OOS kandidat > baseline OOS, DAN
2. expectancy OOS kandidat >= baseline OOS, DAN
3. worst-pool OOS kandidat tidak lebih buruk >10% dari baseline OOS.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from retune_k257b import OOS, evaluate  # noqa: E402
from trenches.config import TrenchesConfig  # noqa: E402


def main() -> int:
    base = TrenchesConfig()
    cands = {
        "absorb10": TrenchesConfig.from_settings(absorb_bars=10),
        "checklist3": TrenchesConfig.from_settings(min_checklist_score=3),
        "combo": TrenchesConfig.from_settings(absorb_bars=10, min_checklist_score=3),
    }
    base_oos = evaluate(base, OOS, "baseline-OOS")
    print(f"OOS pools={len(OOS)}")
    print(f"BASELINE OOS: {base_oos}\n")

    results = {"baseline": base_oos, "candidates": {}, "verdict": {}}
    for name, cfg in cands.items():
        r = evaluate(cfg, OOS, name)
        ok1 = r["total_net"] > base_oos["total_net"]
        ok2 = r["expectancy"] >= base_oos["expectancy"]
        bw = base_oos["worst_pool"]
        ok3 = (r["worst_pool"] >= bw * 1.10) if bw < 0 else (r["worst_pool"] >= bw)
        verdict = "LOLOS" if (ok1 and ok2 and ok3) else "GUGUR"
        results["candidates"][name] = r
        results["verdict"][name] = {"net_ok": ok1, "exp_ok": ok2, "worst_ok": ok3,
                                    "verdict": verdict}
        print(f"[{name}] OOS: {r}")
        print(f"    net_ok={ok1} exp_ok={ok2} worst_ok={ok3} -> {verdict}\n")

    winners = [k for k, v in results["verdict"].items() if v["verdict"] == "LOLOS"]
    if winners:
        print(f"VONIS: {winners} menggantikan default K257 (pilih expectancy tertinggi).")
    else:
        print("VONIS: tidak ada kandidat lolos -> default K257 TETAP (hasil negatif, dicatat).")

    out = Path(__file__).resolve().parent.parent / "logs" / "k257b_retune_oos.json"
    out.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"-> {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
