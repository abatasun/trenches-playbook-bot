import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from trenches import instancelock as il

def test_lockdir_fixed():
    d = str(il.LOCK_DIR).replace("\\", "/").lower()
    assert d.endswith("trenches/locks")

def test_pid_alive_self():
    import os
    assert il._pid_alive(os.getpid()) is True
    assert il._pid_alive(999999) is False
