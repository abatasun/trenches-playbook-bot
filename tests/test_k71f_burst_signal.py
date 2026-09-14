# -*- coding: utf-8 -*-
"""K71f regression: sinyal #2 early-launch burst-buy insider.
Burst >=2 BUY token sama dalam 15 menit + token age <24j → posisi
+ alert. Mencegah regresi implementasi pola 0x30adf61f (OPEN 4x/12m,
ORBIO 8x/2m — terbukti +185.7%)."""
import sys

def test_burst_signal_implemented():
    src = open(r"C:/Users/akunp/AppData/Local/hermes/scripts/insider_sniper_tick.py",
               encoding="utf-8", errors="ignore").read()
    assert "EARLY-LAUNCH" in src, "sinyal #2 burst hilang"
    assert "len(burst) >= 2" in src, "threshold burst >=2 hilang"
    assert "pair_age_h < 24" in src, "usia token <24j hilang"
    assert "burst_fired" in src, "dedupe burst hilang"

def test_burst_window_15m():
    src = open(r"C:/Users/akunp/AppData/Local/hermes/scripts/insider_sniper_tick.py",
               encoding="utf-8", errors="ignore").read()
    assert "900" in src, "window 15 menit (900s) hilang"
