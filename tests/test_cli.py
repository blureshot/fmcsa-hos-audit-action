import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class Tests(unittest.TestCase):
    def run_file(self, data, expected, ext="csv", options=()):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / ("sample input." + ext)
            path.write_text(data, encoding="utf8")
            out = Path(tmp) / "outputs"
            result = subprocess.run(
                [sys.executable, str(ROOT / "check.py"), *options, str(path)],
                capture_output=True,
                text=True,
                env={**os.environ, "GITHUB_OUTPUT": str(out)},
            )
            self.assertEqual(
                result.returncode, int(bool(expected)), result.stdout + result.stderr
            )
            if data == (ROOT / "tests/sample.csv").read_text():
                self.assertIn("Findings: 0", result.stdout)
            self.assertEqual(out.read_text().strip(), f"errors={expected}")

    def test_valid(self):
        self.run_file((ROOT / "tests/sample.csv").read_text(), 0)

    def test_empty(self):
        self.run_file("", 1)

    def test_break(self):
        self.run_file("status,minutes\ndrive,480\non,29\ndrive,1", 1)

    def test_window(self):
        self.run_file("status,minutes\non,840\ndrive,1", 1)

    def test_hours(self):
        self.run_file("status,minutes\ndrive,420\non,30\ndrive,241", 1)

    def test_late_work(self):
        self.run_file("status,minutes\ndrive,60\non,900", 0)

    def test_bad(self):
        self.run_file("status,minutes\non,-1", 1)
