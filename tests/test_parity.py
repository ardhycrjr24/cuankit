"""Cek bahwa aturan di Python dan JS (services/worker) tetap sinkron.

Butuh `node`; kalau tidak ada, tes di-skip. Yang diuji: NIK dan nomor HP yang dibuat oleh
generator JS harus lolos validator Python.
"""

from __future__ import annotations

import json
import shutil
import subprocess
import unittest
from pathlib import Path

from cuankit import check_nik, check_phone

ROOT = Path(__file__).resolve().parents[1]
WORKER = ROOT / "services" / "worker"
NODE = shutil.which("node")

SCRIPT = """
import { makeRng, genNik, genPhone } from "./src/cuankit.js";
const rng = makeRng("parity-2026");
const niks = [], phones = [];
for (let i = 0; i < 100; i++) { niks.push(genNik(rng)); phones.push(genPhone(rng)); }
console.log(JSON.stringify({ niks, phones }));
"""


@unittest.skipUnless(NODE and WORKER.exists(), "node atau services/worker tidak tersedia")
class TestParity(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        r = subprocess.run(
            [NODE, "--input-type=module", "-e", SCRIPT],
            capture_output=True,
            text=True,
            cwd=WORKER,
            timeout=60,
        )
        if r.returncode != 0:
            raise AssertionError(f"node gagal: {r.stderr[-500:]}")
        cls.data = json.loads(r.stdout)

    def test_nik_js_lolos_validator_python(self):
        niks = self.data["niks"]
        self.assertEqual(len(niks), 100)
        bad = [n for n in niks if check_nik(n)]
        self.assertEqual(bad, [], f"NIK dari JS ditolak Python: {bad[:5]}")

    def test_phone_js_lolos_validator_python(self):
        phones = self.data["phones"]
        self.assertEqual(len(phones), 100)
        bad = [p for p in phones if check_phone(p)]
        self.assertEqual(bad, [], f"nomor dari JS ditolak Python: {bad[:5]}")

    def test_kasus_batas_ditolak_kedua_bahasa(self):
        # NIK dengan kode provinsi 99 dan tanggal 31 Feb harus ditolak Python
        self.assertTrue(check_nik("9912341708950001"))
        self.assertTrue(check_nik("3212343102950001"))
        # dan oleh JS lewat checkNik
        script = (
            'import { checkNik } from "./src/cuankit.js";'
            'console.log(JSON.stringify([checkNik("9912341708950001").length > 0,'
            ' checkNik("3212343102950001").length > 0]));'
        )
        r = subprocess.run(
            [NODE, "--input-type=module", "-e", script],
            capture_output=True,
            text=True,
            cwd=WORKER,
            timeout=60,
        )
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(json.loads(r.stdout), [True, True])


if __name__ == "__main__":
    unittest.main()
