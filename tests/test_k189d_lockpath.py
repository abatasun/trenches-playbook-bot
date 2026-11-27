# -*- coding: utf-8 -*-
"""[K189e] Lock harus di direktori tetap (bukan relatif __file__ / clone)."""
import os

from trenches import instancelock as IL


def test_lockdir_fixed():
    d = str(IL.LOCK_DIR).lower()
    assert d.endswith(os.path.join("trenches", "locks").lower())
    assert "src" not in d
