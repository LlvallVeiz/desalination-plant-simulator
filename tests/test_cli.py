import io
import json
import os
import tempfile
import unittest
from contextlib import redirect_stdout

from desalination.cli import main


def run_cli(argv):
    buffer = io.StringIO()
    with redirect_stdout(buffer):
        code = main(argv)
    return code, buffer.getvalue()


class TestCli(unittest.TestCase):
    def test_simulate_text(self):
        code, out = run_cli(["simulate"])
        self.assertEqual(code, 0)
        self.assertIn("SEC", out)
        self.assertIn("kWh/m3", out)

    def test_simulate_json(self):
        code, out = run_cli(["simulate", "--scenario", "brackish", "--json"])
        self.assertEqual(code, 0)
        data = json.loads(out)
        self.assertLess(data["sec_kwh_m3"], 1.5)
        self.assertIn("permeate_tds_mg_l", data)

    def test_simulate_overrides(self):
        code, out = run_cli(["simulate", "--recovery", "0.55",
                             "--fouling", "0.6", "--json"])
        self.assertEqual(code, 0)
        data = json.loads(out)
        self.assertAlmostEqual(data["recovery"], 0.55)
        self.assertGreater(data["feed_pressure_bar"], 59.3)

    def test_compare(self):
        code, out = run_cli(["compare"])
        self.assertEqual(code, 0)
        for name in ("baseline", "heavy-fouling", "brackish"):
            self.assertIn(name, out)

    def test_validate_baseline_passes(self):
        code, out = run_cli(["validate"])
        self.assertEqual(code, 0)
        self.assertNotIn("[FAIL]", out)

    def test_report_writes_markdown(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "report.md")
            code, _ = run_cli(["report", "--output", path])
            self.assertEqual(code, 0)
            with open(path, encoding="utf-8") as handle:
                text = handle.read()
            self.assertIn("# Reverse-Osmosis", text)
            self.assertIn("Scenario comparison", text)

    def test_invalid_input_returns_error_code(self):
        code, _ = run_cli(["simulate", "--recovery", "0.99"])
        self.assertEqual(code, 2)


if __name__ == "__main__":
    unittest.main()
