"""Pytest path setup — pastikan `trenches` & `trenches_cli` bisa di-import dari src/."""
import sys
from pathlib import Path

import pytest

SRC = Path(__file__).resolve().parent.parent / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))


@pytest.fixture(autouse=True)
def _isolate_shadow_exit(tmp_path, monkeypatch):
    """SHADOW-EXIT (13/10) — cegah pytest menulis ke log PRODUKSI.

    Bukti: uji suite 13/10 15:39:46 menulis 6 baris fixture (0xaaaa..aaaa/CRADLE,
    0xabc/TEST) ke logs/regime_shadow_exit.jsonl karena beberapa tes menjalankan
    jalur engine dgn cfg nyata. PATH dialihkan ke tmp_path per tes.
    """
    try:
        from regime import shadow_exit
    except Exception:          # modul belum ada / import gagal → tes tetap jalan
        yield
        return
    monkeypatch.setattr(shadow_exit, "PATH", tmp_path / "regime_shadow_exit.jsonl",
                        raising=False)
    shadow_exit.reset()
    yield


@pytest.fixture(autouse=True)
def _clear_engine_caches():
    """[K190f/g] Cache metadata/OHLCV hidup di memori proses.

    Tanpa reset, tes kedua dgn pool address sama mewarisi payload tes pertama
    (bukti: k43b_healthy_not_flagged gagal karena cache dari tes sebelumnya).
    """
    try:
        from regime import engine as _E
        _E._META_CACHE.clear()
        _E._OHLCV_CACHE.clear()
    except Exception:
        pass
    yield
