# -*- coding: utf-8 -*-
"""[K189 27/11] Lock single-instance atomik (named mutex Windows)."""

import ctypes
import sys

_HANDLES = []


def acquire(name, label="instance"):
    try:
        k32 = ctypes.WinDLL("kernel32", use_last_error=True)
        h = k32.CreateMutexW(None, False, "Local\\trenches_" + name)
        if not h:
            return True
        if ctypes.get_last_error() == 183:
            print("[guard] " + label + " lain masih jalan -> exit 3")
            sys.exit(3)
        _HANDLES.append(h)
        return True
    except Exception:
        return True
