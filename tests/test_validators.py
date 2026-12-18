from __future__ import annotations

import random
import unittest
from datetime import date

from cuankit import check_nik, check_phone, gen_nik, gen_phone, parse


class TestNik(unittest.TestCase):
    def test_generated_nik_always_valid(self):
        r = random.Random(42)
        for _ in range(500):
            nik = gen_nik(rng=r)
            self.assertEqual(len(nik), 16)
            self.assertEqual(check_nik(nik), [], msg=f"NIK gagal: {nik}")

    def test_female_encoding(self):
        nik = gen_nik(birth_date=date(1995, 8, 17), female=True, province=32, serial=7)
        self.assertEqual(nik[6:8], "57")  # 17 + 40
        self.assertEqual(check_nik(nik), [])
        info = parse(nik)
        self.assertEqual(info["jenis_kelamin"], "P")
        self.assertEqual(info["provinsi"], "Jawa Barat")

    def test_male_encoding(self):
        nik = gen_nik(birth_date=date(1995, 8, 17), female=False, province=31, serial=7)
        self.assertEqual(nik[6:8], "17")
        self.assertEqual(parse(nik)["jenis_kelamin"], "L")

    def test_bad_province(self):
        self.assertTrue(any("provinsi" in e for e in check_nik("9912341708950001")))

    def test_bad_date(self):
        nik = "3212343102950001"  # 31 Februari
        self.assertTrue(any("tanggal" in e for e in check_nik(nik)))

    def test_zero_serial_rejected(self):
        nik = gen_nik(birth_date=date(1990, 1, 1), female=False, province=32, serial=1)[:12] + "0000"
        self.assertTrue(any("urut" in e for e in check_nik(nik)))

    def test_length_and_nonnumeric(self):
        self.assertTrue(check_nik("12345"))
        self.assertTrue(check_nik("32ab341708950001"))
        self.assertTrue(check_nik(""))


class TestPhone(unittest.TestCase):
    def test_generated_phone_valid(self):
        r = random.Random(7)
        for _ in range(300):
            p = gen_phone(rng=r)
            self.assertEqual(check_phone(p), [], msg=f"HP gagal: {p}")
            self.assertTrue(p.startswith("08"))

    def test_phone_normalization(self):
        self.assertEqual(check_phone("+6281234567890"), [])
        self.assertEqual(check_phone("0812-3456-7890"), [])

    def test_phone_invalid(self):
        self.assertTrue(check_phone("0812345"))                 # terlalu pendek
        self.assertTrue(check_phone("0712345678"))              # bukan seluler
        self.assertTrue(any("prefix" in e for e in check_phone("084112345678")))  # prefix tak dikenal


if __name__ == "__main__":
    unittest.main()
