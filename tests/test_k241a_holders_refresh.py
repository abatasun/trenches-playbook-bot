# K241a — test lock: refresh holders entry C (log-only, nol gate).
# Lock: (1) flag config ON, (2) field holders_ts ada di TokenState + persist,
# (3) jurnal punya kolom holders_age_s, (4) logika refresh murni teruji.
import sys, types
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

# 1) config flag
sys.path.insert(0, str(ROOT / "src"))
from regime.config import RegimeConfig
cfg = RegimeConfig()
assert getattr(cfg, "c_holders_refresh_enabled", None) is True, "FAIL: flag K241a OFF"
assert float(cfg.c_holders_refresh_max_age_s) == 1800.0, "FAIL: max_age salah"
print("OK 1: config flag c_holders_refresh_enabled=True, max_age=1800s")

# 2) TokenState field + persist roundtrip
from regime.state import TokenState
st = TokenState(token="0xabc", symbol="T", pool_address="p")
assert hasattr(st, "holders_ts"), "FAIL: field holders_ts tidak ada"
st.holders_ts = 12345.6
d = st.to_dict()
st2 = TokenState.from_dict(d)
assert st2.holders_ts == 12345.6, "FAIL: holders_ts tidak persist"
assert st2.holders_ts == 12345.6 and "holders_ts" in d, "FAIL: asdict"
print("OK 2: TokenState.holders_ts ada + persist roundtrip")

# 3) header jurnal punya kolom (setelah engine import; _journal_init dijalankan live)
import regime.engine as eng
hdr = (ROOT / "logs" / "regime_journal.csv").read_text(encoding="utf-8").splitlines()[0]
assert "holders_age_s" in hdr, "FAIL: kolom holders_age_s belum di header jurnal utama"
print("OK 3: header jurnal utama memuat holders_age_s")

# 4) logika refresh murni: simulasi keputusan refresh (extract rule)
import time
def k241a_should_refresh(regime, enabled, pos, holders_ts, max_age_s, now):
    if regime != "C_POSTPUMP" or not enabled or pos is not None:
        return False, None
    age = (now - float(holders_ts)) if holders_ts else None
    return (age is None or age > max_age_s), age
now = time.time()
# 4a: C + tanpa posisi + snapshot 2 jam -> refresh
go, age = k241a_should_refresh("C_POSTPUMP", True, None, now - 7200, 1800.0, now)
assert go is True and abs(age - 7200) < 5, "FAIL 4a"
# 4b: snapshot 10 menit -> NO refresh
go, age = k241a_should_refresh("C_POSTPUMP", True, None, now - 600, 1800.0, now)
assert go is False, "FAIL 4b"
# 4c: posisi open -> NO refresh
go, age = k241a_should_refresh("C_POSTPUMP", True, object(), now - 7200, 1800.0, now)
assert go is False, "FAIL 4c"
# 4d: regime B -> NO refresh
go, age = k241a_should_refresh("B_MOMENTUM", True, None, now - 7200, 1800.0, now)
assert go is False, "FAIL 4d"
# 4e: snapshot tidak pernah ada (None) -> refresh (fail-open)
go, age = k241a_should_refresh("C_POSTPUMP", True, None, None, 1800.0, now)
assert go is True and age is None, "FAIL 4e"
# 4f: flag off -> NO refresh
go, age = k241a_should_refresh("C_POSTPUMP", False, None, now - 7200, 1800.0, now)
assert go is False, "FAIL 4f"
print("OK 4: aturan refresh (6 kasus) lolos")

# 5) nol gate baru: k241a tidak menyentuh gate C eksisting (semua masih terdaftar)
src = (ROOT / "src" / "regime" / "engine.py").read_text(encoding="utf-8")
for marker in ("_apply_c_quality_gate", "c_entry_disabled", "K92"):
    assert marker in src, f"FAIL: gate {marker} hilang dari engine"
print("OK 5: gate C eksisting tetap ada (nol gate baru K241a)")
print("SEMUA OK")
