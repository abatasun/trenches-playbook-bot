"""LP Yield live entry point — wrapper utk RUN_LP_YIELD_LIVE.bat.

Tee pattern: stdout → console + file sekaligus (window hidup, log tersimpan).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))


class _Tee:
    """stdout → console + file sekaligus."""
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
        for f in (sys.__stdout__, self.file):
            try:
                f.flush()
            except Exception:
                pass


_log_path = Path(__file__).resolve().parent / "logs" / "lp_yield_live.log"
_log_path.parent.mkdir(parents=True, exist_ok=True)
sys.stdout = _Tee(_log_path)
sys.stderr = _Tee(_log_path)

from lp_yield.runner import run_forever

if __name__ == "__main__":
    raise SystemExit(run_forever())