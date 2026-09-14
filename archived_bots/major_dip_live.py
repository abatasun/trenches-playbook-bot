"""Major Dip Reclaim live entry point — wrapper utk RUN_MAJOR_DIP.bat."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from major_dip.runner import run_forever

if __name__ == "__main__":
    raise SystemExit(run_forever())
