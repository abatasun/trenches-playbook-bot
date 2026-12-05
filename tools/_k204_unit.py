# -*- coding: utf-8 -*-
# Unit test K204: shadow_tp_sl_lane_c (tick + close + gate regime + rollback flag)
import sys, json, os, time
sys.path.insert(0, "D:/bots/trenches-playbook-bot/src")

from regime import shadow_tp_sl_lane_c as M
# [FIX 29/11] sandbox: test TIDAK boleh nulis jsonl produksi
M.PATH = M.PATH.with_name("regime_shadow_tpsl_c_UNITTEST.jsonl")

OUT = []
def p(*a): OUT.append(" ".join(str(x) for x in a))

class Cfg:
    shadow_tpsl_c_enabled = True

# reset + bersihkan file uji
M.reset()
if M.PATH.exists():
    M.PATH.unlink()

cfg = Cfg()

# 1) Regime salah -> None
r = M.observe_tick(cfg, "0xABC", "TOK", "B_MOMENTUM", 1.11, 1.0)
assert r is None, "harus None utk regime B"
p("1) gate regime: OK (B_MOMENTUM diabaikan)")

# 2) harga netral -> None, tanpa baris
r = M.observe_tick(cfg, "0xC1", "NEU", "C_POSTPUMP", 1.05, 1.0)
assert r is None
assert not M.PATH.exists() or M.report()["tracked"] == 1
p("2) tick netral: OK (nol baris)")

# 3) TP terpicu: live 1.11 >= 1.10
r = M.observe_tick(cfg, "0xC1", "WINTP", "C_POSTPUMP", 1.11, 1.0)
assert r and r["status"] == "would_tp", r
p("3) would-TP terpicu: OK")

# 4) dedupe: tick berikutnya tak nulis lagi
before = M.report()
r = M.observe_tick(cfg, "0xC1", "WINTP", "C_POSTPUMP", 1.12, 1.0)
assert r is None
p("4) dedupe TP: OK")

# 5) close dgn outcome +5% (TP-nya tidak dieksekusi live, outcome nyata +5) -> delta +5pp
ok = M.observe_close(cfg, "0xC1", "WINTP", "C_POSTPUMP",
                     exit_reason="NOMFE", outcome_pct=5.0, usd=50.0, mfe_pct=12.0)
assert ok
p("5) close pasangan TP: OK")

# 6) SL terpicu: live 0.84 <= 0.85
r = M.observe_tick(cfg, "0xC2", "WINSL", "C_POSTPUMP", 0.84, 1.0)
assert r and r["status"] == "would_sl", r
ok = M.observe_close(cfg, "0xC2", "WINSL", "C_POSTPUMP",
                     exit_reason="trailing", outcome_pct=-32.0, usd=-320.0, mfe_pct=1.0)
assert ok
p("6) would-SL + close (never-went -32%): OK")

# 7) rollback flag off -> None / False
class CfgOff(Cfg):
    shadow_tpsl_c_enabled = False
r = M.observe_tick(CfgOff(), "0xC3", "X", "C_POSTPUMP", 0.80, 1.0)
assert r is None
ok = M.observe_close(CfgOff(), "0xC3", "X", "C_POSTPUMP", outcome_pct=-1.0)
assert ok is False
p("7) rollback flag: OK")

# 8) fail-open: input sampah tak raise
r = M.observe_tick(cfg, "0xC4", "Y", "C_POSTPUMP", None, None)
assert r is None
r = M.observe_tick(cfg, "0xC4", "Y", "C_POSTPUMP", "abc", "def")
assert r is None
p("8) fail-open input sampah: OK")

# baca jsonl hasil
rows = [json.loads(l) for l in open(M.PATH, encoding="utf-8")]
ev = [(r["event"], r.get("status") or r.get("would_first"), r.get("cf_delta_pp")) for r in rows]
p("jsonl rows:", len(rows))
for e in ev:
    p("  ", e)
assert any(e[0] == "tick" and e[1] == "would_tp" for e in ev)
assert any(e[0] == "tick" and e[1] == "would_sl" for e in ev)
c1 = [r for r in rows if r["event"] == "close" and r["symbol"] == "WINTP"][0]
assert c1["would_pct"] == 10.0 and c1["cf_delta_pp"] == 5.0, c1
c2 = [r for r in rows if r["event"] == "close" and r["symbol"] == "WINSL"][0]
assert c2["would_pct"] == -15.0 and c2["cf_delta_pp"] == 17.0, c2
p("9) isi jsonl & delta counterfactual: OK (+5pp & +17pp sesuai harapan)")

# 10) config terbaca dgn field baru
from regime.config import RegimeConfig
c = RegimeConfig()
p("10) RegimeConfig(): shadow_tpsl_c_enabled =", getattr(c, "shadow_tpsl_c_enabled", "!!TIDAK ADA!!"))
assert getattr(c, "shadow_tpsl_c_enabled", False) is True

# 11) engine.py import bersih (compile level)
import py_compile
for f in ("D:/bots/trenches-playbook-bot/src/regime/engine.py",
          "D:/bots/trenches-playbook-bot/src/regime/config.py",
          "D:/bots/trenches-playbook-bot/src/regime/shadow_tp_sl_lane_c.py"):
    py_compile.compile(f, doraise=True)
p("11) py_compile engine/config/modul: OK")

p("")
p("SEMUA 11 CHECK HIJAU")
open("D:/bots/_konsol_k204_unit.txt", "w", encoding="utf-8").write("\n".join(OUT))
print("\n".join(OUT))
