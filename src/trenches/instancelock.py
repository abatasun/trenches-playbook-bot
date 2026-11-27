# -*- coding: utf-8 -*-
"""[K189 27/11] Lock single-instance atomik, LINTAS SESI.

Kenapa bukan cuma named mutex:
- Mutex dengan prefix "Local\\" hanya berlaku per-sesi Windows. Terbukti 27/11:
  lane yang dijalankan Task Scheduler (sesi user) dan lane yang dijalankan dari
  proses lain (sesi berbeda) sama-sama lolos -> dua instance menulis state/log
  yang sama. Prefix "Global\\" butuh SeCreateGlobalPrivilege (tidak selalu ada
  untuk token user biasa), jadi tidak bisa diandalkan sendirian.
- Lock file berbasis __file__ juga gagal: clone lane di direktori berbeda
  memakai file lock berbeda, jadi tidak saling melihat.

Solusi: lock file eksklusif di satu direktori tetap milik mesin
(%LOCALAPPDATA%\\trenches\\locks), berisi PID + waktu. Lock dianggap basi kalau
proses pemiliknya sudah mati, jadi crash tidak membuat lane terkunci selamanya.
Named mutex tetap dipakai sebagai lapis kedua (Global dulu, Local fallback).
"""

import ctypes
import os
import sys
import tempfile
import time

LOCK_DIR = os.path.join(
    os.environ.get("LOCALAPPDATA") or tempfile.gettempdir(), "trenches", "locks"
)

_HANDLES = []


def _pid_alive(pid):
    """True kalau proses dengan PID itu masih hidup (Windows, tanpa psutil)."""
    if pid <= 0:
        return False
    k32 = ctypes.WinDLL("kernel32", use_last_error=True)
    SYNCHRONIZE = 0x00100000
    h = k32.OpenProcess(SYNCHRONIZE, False, pid)
    if not h:
        return False
    try:
        # WAIT_TIMEOUT (0x102) = masih berjalan; 0 = sudah selesai
        return k32.WaitForSingleObject(h, 0) == 0x102
    finally:
        k32.CloseHandle(h)


def _try_file_lock(path):
    """Coba buat lock file eksklusif. Kembalikan (ok, pid_pemilik_lama)."""
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
    except Exception:
        pass
    for _ in range(2):
        try:
            fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        except FileExistsError:
            try:
                raw = open(path, "r", encoding="utf-8", errors="ignore").read()
                old = int((raw.split()[0] if raw.split() else "0") or 0)
            except Exception:
                old = 0
            if old and _pid_alive(old):
                return False, old
            if old == os.getpid():
                return False, old
            # basi (pemilik mati / file rusak) -> bersihkan lalu coba lagi
            try:
                os.remove(path)
            except Exception:
                return False, old
            continue
        except Exception:
            return True, 0
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write("%d %d\n" % (os.getpid(), int(time.time())))
        return True, 0
    return False, 0


def acquire(name, label="instance"):
    """Pastikan hanya satu instance per nama lane. Konflik -> SystemExit(3)."""
    path = os.path.join(LOCK_DIR, name + ".lock")
    ok, owner = _try_file_lock(path)
    if not ok:
        print(
            "[guard] %s lain masih jalan (pid=%s, lock=%s) -> exit 3"
            % (label, owner or "?", path)
        )
        sys.exit(3)

    # Lapis kedua: named mutex (Global kalau diizinkan, Local sebagai fallback).
    for prefix in ("Global\\", "Local\\"):
        try:
            k32 = ctypes.WinDLL("kernel32", use_last_error=True)
            h = k32.CreateMutexW(None, False, prefix + "trenches_" + name)
            if not h:
                continue
            if ctypes.get_last_error() == 183:
                print("[guard] %s lain masih jalan (mutex %s) -> exit 3" % (label, prefix))
                sys.exit(3)
            _HANDLES.append(h)
            break
        except Exception:
            continue
    return True


def release(name):
    """Lepas lock file (dipakai saat shutdown rapi; opsional)."""
    try:
        path = os.path.join(LOCK_DIR, name + ".lock")
        raw = open(path, "r", encoding="utf-8", errors="ignore").read()
        if int((raw.split() or ["0"])[0] or 0) == os.getpid():
            os.remove(path)
    except Exception:
        pass
