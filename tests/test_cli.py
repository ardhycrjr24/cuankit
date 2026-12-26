import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def run(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, "-m", "cuankit", *args],
        capture_output=True,
        text=True,
        cwd=ROOT,
        env={"PYTHONPATH": str(ROOT / "src"), "PATH": "/usr/bin:/bin"},
    )


class TestCli(unittest.TestCase):
    def test_nik_lines(self):
        r = run("nik", "3")
        self.assertEqual(r.returncode, 0, r.stderr)
        lines = r.stdout.strip().splitlines()
        self.assertEqual(len(lines), 3)
        self.assertTrue(all(len(x) == 16 and x.isdigit() for x in lines))

    def test_count_alias(self):
        r = run("nik", "--count", "5")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(len(r.stdout.strip().splitlines()), 5)

    def test_json_format_deterministic_seed(self):
        a = run("nik", "2", "--seed", "1", "--format", "json")
        b = run("nik", "2", "--seed", "1", "--format", "json")
        self.assertEqual(a.stdout, b.stdout)
        data = json.loads(a.stdout)
        self.assertEqual(len(data), 2)

    def test_sql_format(self):
        r = run("phone", "2", "--format", "sql", "--table", "users", "--column", "phone")
        self.assertIn("INSERT INTO users (phone) VALUES", r.stdout)

    def test_nama_sql_format(self):
        r = run("nama", "2", "--seed", "1", "--format", "sql", "--table", "users", "--column", "name")
        self.assertEqual(r.returncode, 0, r.stderr)
        lines = r.stdout.strip().splitlines()
        self.assertEqual(len(lines), 3)
        self.assertEqual(lines[0], "INSERT INTO users (name) VALUES")
        self.assertTrue(lines[1].startswith("  ('") and lines[1].endswith("'),"), lines[1])
        self.assertTrue(lines[2].startswith("  ('") and lines[2].endswith("');"), lines[2])

    def test_sql_format_escapes_apostrophe(self):
        script = "from cuankit.formats import render; print(render([\"O'Brien\"], 'sql', 'name', 'users'))"
        r = subprocess.run(
            [sys.executable, "-c", script],
            capture_output=True,
            text=True,
            cwd=ROOT,
            env={"PYTHONPATH": str(ROOT / "src"), "PATH": "/usr/bin:/bin"},
        )
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("  ('O''Brien');", r.stdout)

    def test_csv_format(self):
        r = run("nama", "2", "--format", "csv")
        self.assertEqual(r.stdout.splitlines()[0], "value")
        self.assertEqual(len(r.stdout.strip().splitlines()), 3)

    def test_validate_exit_codes(self):
        good = run("validate", "nik", "3212341708950001")
        self.assertEqual(good.returncode, 0, good.stdout)
        bad = run("validate", "nik", "9912341708950001")
        self.assertEqual(bad.returncode, 1)
        self.assertIn("TIDAK VALID", bad.stdout)

    def test_unknown_province(self):
        r = run("nik", "--province", "99")
        self.assertEqual(r.returncode, 2)
        self.assertIn("tidak dikenal", r.stderr)


if __name__ == "__main__":
    unittest.main()
