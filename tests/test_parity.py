"""Tes untuk replica-diff/parity.py — ditulis dari spesifikasi, bukan disalin."""

import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


parity = load_module("parity", ROOT / "replica-diff" / "parity.py")

CSV_HEADER = "feature,area,priority,original,clone,notes\n"


def write_csv(directory, body):
    path = Path(directory) / "features.csv"
    path.write_text(CSV_HEADER + body, encoding="utf-8")
    return path


class TestScore(unittest.TestCase):
    def test_all_yes_is_100(self):
        rows = [
            {"feature": "Login", "area": "Auth", "priority": "must", "clone": "yes"},
            {"feature": "Dashboard", "area": "Dash", "priority": "should", "clone": "yes"},
        ]
        result = parity.score(rows)
        self.assertEqual(result["score"], 100.0)
        self.assertEqual(result["missing_must"], [])

    def test_partial_counts_half(self):
        rows = [
            {"feature": "Login", "area": "Auth", "priority": "must", "clone": "partial"},
        ]
        result = parity.score(rows)
        self.assertEqual(result["score"], 50.0)

    def test_weights_must_over_could(self):
        rows = [
            {"feature": "Login", "area": "Auth", "priority": "must", "clone": "yes"},
            {"feature": "Ekspor", "area": "Laporan", "priority": "could", "clone": "no"},
        ]
        result = parity.score(rows)
        # (3*1 + 1*0) / (3 + 1) = 75%
        self.assertEqual(result["score"], 75.0)

    def test_missing_must_listed(self):
        rows = [
            {"feature": "Login", "area": "Auth", "priority": "must", "clone": "no"},
            {"feature": "Ekspor", "area": "Laporan", "priority": "could", "clone": "no"},
        ]
        result = parity.score(rows)
        self.assertEqual(result["missing_must"], ["Login"])


class TestLoadRows(unittest.TestCase):
    def test_skip_rows_excluded(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = write_csv(
                tmp,
                "Login,Auth,must,yes,yes,\n"
                "Marketplace,Integrasi,could,yes,skip,jaringan milik asli\n",
            )
            rows = parity.load_rows(path)
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0]["feature"], "Login")

    def test_missing_file_exits_2(self):
        with self.assertRaises(SystemExit) as caught:
            parity.load_rows("/tmp/tidak-ada-features-xyz.csv")
        self.assertEqual(caught.exception.code, 2)

    def test_unknown_clone_value_exits_2(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = write_csv(tmp, "Login,Auth,must,yes,mungkin,\n")
            with self.assertRaises(SystemExit) as caught:
                parity.load_rows(path)
            self.assertEqual(caught.exception.code, 2)


class TestMain(unittest.TestCase):
    def test_main_returns_1_when_must_missing(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = write_csv(tmp, "Login,Auth,must,yes,no,\n")
            self.assertEqual(parity.main([str(path)]), 1)

    def test_main_returns_0_when_clean(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = write_csv(tmp, "Login,Auth,must,yes,yes,\n")
            self.assertEqual(parity.main([str(path)]), 0)

    def test_main_json_output(self):
        import io
        from contextlib import redirect_stdout

        with tempfile.TemporaryDirectory() as tmp:
            path = write_csv(tmp, "Login,Auth,must,yes,yes,\n")
            buffer = io.StringIO()
            with redirect_stdout(buffer):
                code = parity.main([str(path), "--json"])
            self.assertEqual(code, 0)
            self.assertIn('"score": 100.0', buffer.getvalue())


if __name__ == "__main__":
    unittest.main()
