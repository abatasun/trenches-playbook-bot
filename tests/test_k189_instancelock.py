# -*- coding: utf-8 -*-
"""[K189 27/11] Lock single-instance harus atomik (named mutex)."""
import pytest

from trenches import instancelock as IL


def test_acquire_pertama_lolos():
    IL.acquire("pytest_k189_a", "test")


def test_acquire_kedua_exit3():
    with pytest.raises(SystemExit) as e:
        IL.acquire("pytest_k189_a", "test")
    assert e.value.code == 3


def test_nama_beda_lolos():
    IL.acquire("pytest_k189_b", "test")