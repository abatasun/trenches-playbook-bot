# -*- coding: utf-8 -*-
"""Restart engine regime (pola 10/10 terbukti): kill child -> shim,
parent cmd /K RUN_REGIME.bat dibiarkan respawn +-15s, lalu verifikasi.
Izin eksplisit user via 'Ya a+c' (01/11) — deploy K129+K130.
"""
import os
import sys
import time

import psutil

MARK = "regime_live"  # live: `python -m regime_live` (bukan regime_live.py)
LOG = r"D:\bots\trenches-playbook-bot\logs\runner_stdout.log"


def find_engine_procs():
    """Return (shim, child) — shim = venv python (parent cmd), child = base interpreter (parent shim)."""
    procs = []
    for p in psutil.process_iter(["pid", "ppid", "name", "cmdline", "create_time"]):
        try:
            cl = " ".join(p.info["cmdline"] or [])
            if MARK in cl and "regime-tg-bot" not in cl and "hermes" not in cl.lower():
                procs.append(p)
        except Exception:
            continue
    return procs


def main():
    procs = find_engine_procs()
    print("sebelum kill:", [(p.pid, p.info["create_time"]) for p in procs])
    if not procs:
        print("FATAL: tidak ada proses engine — JANGAN start manual tanpa cek wrapper")
        sys.exit(1)

    # urutan kill: child (ppid = shim) dulu, lalu shim
    pids = {p.pid: p for p in procs}
    children = [p for p in procs if p.info["ppid"] in pids]
    shims = [p for p in procs if p.info["ppid"] not in pids]
    for p in children + shims:
        try:
            print(f"kill {p.pid} ({'child' if p in children else 'shim'})")
            p.terminate()
        except psutil.NoSuchProcess:
            pass
    time.sleep(6)
    for p in children + shims:
        try:
            if p.is_running():
                p.kill()
        except psutil.NoSuchProcess:
            pass

    print("menunggu respawn via RUN_REGIME.bat :loop (max 90s)...")
    deadline = time.time() + 90
    while time.time() < deadline:
        time.sleep(5)
        now = find_engine_procs()
        if len(now) >= 2:
            break
    procs2 = find_engine_procs()
    print("sesudah respawn:", [(p.pid, time.strftime("%H:%M:%S", time.localtime(p.info["create_time"]))) for p in procs2])
    if len(procs2) < 2:
        print("FATAL: respawn tidak lengkap")
        sys.exit(2)

    # verifikasi create_time > mtime patch (kode baru hidup)
    mtime_engine = os.path.getmtime(r"D:\bots\trenches-playbook-bot\src\regime\engine.py")
    mtime_cfg = os.path.getmtime(r"D:\bots\trenches-playbook-bot\src\regime\config.py")
    ok_ct = all(p.info["create_time"] > max(mtime_engine, mtime_cfg) for p in procs2)
    print(f"create_time > mtime patch: {ok_ct}")
    if not ok_ct:
        sys.exit(3)
    print("RESTART OK")


if __name__ == "__main__":
    main()
