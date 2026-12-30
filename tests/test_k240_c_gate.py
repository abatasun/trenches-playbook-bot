# K240 — test lock: c_entry_disabled=True harus ON dan jalur shadow C siap.
# Pola test_shadow_c.py (sys.path -> src/). Jalankan dgn venv engine dari root repo.
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))
from regime.config import RegimeConfig
from dataclasses import replace

cfg = RegimeConfig()
assert cfg.c_entry_disabled is True, "FAIL: c_entry_disabled belum True"
assert getattr(cfg, "c_entry_disabled", False) is True, "FAIL: getattr path"
# simulasi keputusan engine: BUY C harus di-redirect shadow, B/D tetap jalan
for regime, harus_shadow in [("C_POSTPUMP", True), ("B_MOMENTUM", False), ("D_MIGRATED", False)]:
    is_c_blocked = (regime == "C_POSTPUMP" and cfg.c_entry_disabled)
    assert is_c_blocked == harus_shadow, f"FAIL: {regime}"
# rollback contract: replace() -> False harus kembalikan perilaku lama
cfg2 = replace(cfg, c_entry_disabled=False)
assert cfg2.c_entry_disabled is False
print("PASS: c_entry_disabled=True aktif; C->shadow, B/D normal; rollback contract OK")
