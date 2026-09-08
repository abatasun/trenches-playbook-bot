"""Regime engine v2 entry point — wrapper utk RUN_REGIME.bat."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

# stdout di-redirect ke file oleh .bat → paksa line-buffered agar log/window live
# (lesson: scheduled bot tanpa tee = output hilang di buffer berjam-jam)
class _Tee:
    """stdout → console + file sekaligus (window hidup + log tersimpan)."""
    def __init__(self, path):
        self.file = open(path, "a", buffering=1, encoding="utf-8", errors="ignore")
    def write(self, s):
        try:
            sys.__stdout__.write(s)
        except Exception:
            pass
        try:
            self.file.write(s)
            self.file.flush()
        except Exception:
            pass
    def flush(self):
        try:
            sys.__stdout__.flush()
        except Exception:
            pass
        try:
            self.file.flush()
        except Exception:
            pass

_log_path = Path(__file__).resolve().parent / "logs" / "regime_live.log"
_log_path.parent.mkdir(parents=True, exist_ok=True)
sys.stdout = _Tee(_log_path)
sys.stderr = _Tee(_log_path)

from regime.engine import run_forever

if __name__ == "__main__":
    raise SystemExit(run_forever())
