# -*- coding: utf-8 -*-
"""[K189 27/11] Pacing Gecko + stagger siklus (test).

Probe 27/11: 5 dari 6 request Gecko kena 429 walau jeda 8s. Sebab: dua lane
scan 40 token x 2 call = burst 80 call/menit vs plafon ~30.
Fix: gap 6s/proses (10/menit) + stagger jadwal per instance.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from regime import engine as E


def test_gap_default_enam_detik():
    assert E._GECKO_MIN_GAP_S == float(os.environ.get("GECKO_MIN_GAP_S", "6.0"))


def test_gap_minimal_satu_detik():
    assert E._GECKO_MIN_GAP_S >= 1.0


def test_retry_tetap_ada():
    assert E._GECKO_RETRY_S >= 3.0


class TestStagger:
    def test_offset_nol_tanpa_tunda(self):
        assert E._cycle_wait_s(0, 5, 30) == 0

    def test_menit_belum_sampai(self):
        # offset 20, sekarang menit 5 detik 30 -> 14 menit 30 detik
        assert E._cycle_wait_s(20, 5, 30) == 14 * 60 + 30

    def test_sudah_pas_tanpa_tunda(self):
        assert E._cycle_wait_s(20, 20, 0) == 0
        assert E._cycle_wait_s(20, 20, 45) == 0

    def test_lewat_tengah_jam_bungkus(self):
        # menit 50 -> nunggu sampai menit 20 berikutnya = 30 menit
        assert E._cycle_wait_s(20, 50, 10) == 30 * 60 - 10

    def test_tunggu_terlalu_lama_dilewati(self):
        # menit 21, offset 20 -> 59 menit > 55 menit: jangan tidur
        assert E._cycle_wait_s(20, 21, 0) == 0

    def test_offset_negatif_tanpa_tunda(self):
        assert E._cycle_wait_s(-5, 10, 0) == 0

