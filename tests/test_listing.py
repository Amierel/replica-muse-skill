"""Tes untuk replica-launch/listing.py — ditulis dari spesifikasi, bukan disalin."""

import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


listing = load_module("listing", ROOT / "replica-launch" / "listing.py")

CLEAN = {
    "title": "ContohAplikasi",
    "subtitle": "Atur jadwalmu",
    "description": "Aplikasi penjadwalan untuk tim kecil.",
    "keywords": "jadwal,booking,kalender",
    "avoid": ["Nama Aplikasi Asli"],
}


def write_listing(directory, data):
    path = Path(directory) / "listing.json"
    path.write_text(json.dumps(data), encoding="utf-8")
    return path


class TestCheckListing(unittest.TestCase):
    def test_clean_listing_no_issues(self):
        self.assertEqual(listing.check_listing(dict(CLEAN), [], {
            "title": 30, "subtitle": 30, "description": 4000, "keywords": 100,
        }), [])

    def test_title_too_long(self):
        data = dict(CLEAN, title="A" * 31)
        issues = listing.check_listing(data, [], {
            "title": 30, "subtitle": 30, "description": 4000, "keywords": 100,
        })
        self.assertTrue(any("Judul" in issue for issue in issues))

    def test_ranking_claim_in_title(self):
        data = dict(CLEAN, title="Aplikasi #1 Terbaik")
        issues = listing.check_listing(data, [], {
            "title": 30, "subtitle": 30, "description": 4000, "keywords": 100,
        })
        self.assertTrue(any("ranking" in issue for issue in issues))

    def test_avoid_term_in_description(self):
        data = dict(CLEAN, description="Lebih baik dari Nama Aplikasi Asli.")
        issues = listing.check_listing(data, [], {
            "title": 30, "subtitle": 30, "description": 4000, "keywords": 100,
        })
        self.assertTrue(any("Nama Aplikasi Asli" in issue for issue in issues))

    def test_empty_title_flagged(self):
        data = dict(CLEAN, title="")
        issues = listing.check_listing(data, [], {
            "title": 30, "subtitle": 30, "description": 4000, "keywords": 100,
        })
        self.assertTrue(any("Judul kosong" in issue for issue in issues))


class TestMain(unittest.TestCase):
    def test_main_clean_returns_0(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = write_listing(tmp, CLEAN)
            self.assertEqual(listing.main([str(path)]), 0)

    def test_main_with_issues_returns_1(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = write_listing(tmp, dict(CLEAN, title="B" * 40))
            self.assertEqual(listing.main([str(path)]), 1)

    def test_invalid_json_exits_2(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "listing.json"
            path.write_text("{bukan json", encoding="utf-8")
            with self.assertRaises(SystemExit) as caught:
                listing.main([str(path)])
            self.assertEqual(caught.exception.code, 2)


if __name__ == "__main__":
    unittest.main()
