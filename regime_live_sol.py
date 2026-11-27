"""[K188 27/11] Entry point engine instance SOLANA — clone D:/bots/trenches-solana.

Kenapa modul terpisah (bukan memakai regime_live): watchdog RH
(AppData/Local/hermes/scripts/regime_watchdog.py, guard K54b) menghitung
proses ber-CommandLine 'regime_live' sebagai "engine RH masih hidup".
Kalau instance Solana ikut match, RH yang mati tidak akan di-restart.
Nama 'regime_live_sol' TIDAK match regex watchdog RH — isolasi alert tetap utuh.

Perilaku identik regime_live.py: tee stdout/stderr ke logs/regime_live.log
(rotasi 20MB x3), lalu run_forever(). Network disetel via env
TRENCHES_NETWORK=solana (oleh RUN_SOLANA.bat) → dibaca RegimeConfig + engine.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))


class _Tee:
    """stdout → console + file sekaligus (pola regime_live.py, rotasi 20MB x3)."""
    _ROTATE_BYTES = 20 * 1024 * 1024
    _ROTATE_KEEP = 3

    def __init__(self, path):
        self.path = Path(path)
        self.file = open(self.path, "a", buffering=1, encoding="utf-8", errors="ignore")
        self._n = 0

    def _maybe_rotate(self):
        try:
            if self.path.stat().st_size < self._ROTATE_BYTES:
                return
            self.file.close()
            for i in range(self._ROTATE_KEEP - 1, 0, -1):
                src = self.path.with_suffix(self.path.suffix + f".{i}")
                dst = self.path.with_suffix(self.path.suffix + f".{i + 1}")
                if src.exists():
                    if dst.exists():
                        dst.unlink()
                    src.rename(dst)
            first = self.path.with_suffix(self.path.suffix + ".1")
            if first.exists():
                first.unlink()
            self.path.rename(first)
        except Exception:
            pass
        finally:
            try:
                self.file = open(self.path, "a", buffering=1, encoding="utf-8", errors="ignore")
            except Exception:
                self.file = None

    def write(self, s):
        try:
            sys.__stdout__.write(s)
        except Exception:
            pass
        try:
            if self.file is None:
                self.file = open(self.path, "a", buffering=1, encoding="utf-8", errors="ignore")
            self.file.write(s)
            self.file.flush()
            self._n += 1
            if self._n >= 300:
                self._n = 0
                self._maybe_rotate()
        except Exception:
            pass

    def flush(self):
        try:
            sys.__stdout__.flush()
        except Exception:
            pass
        try:
            if self.file:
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
