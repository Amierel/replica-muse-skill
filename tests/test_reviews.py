"""Tes untuk replica-entrepreneur/reviews.py — ditulis dari spesifikasi."""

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


reviews = load_module("reviews", ROOT / "replica-entrepreneur" / "reviews.py")

CSV_HEADER = "source,url,date,rating,text\n"
THEMES = {
    "themes": [
        {"name": "harga", "keywords": ["mahal", "harga"]},
        {"name": "bug", "keywords": ["error", "crash"]},
    ]
}


def write_files(directory, csv_body, themes=THEMES):
    csv_path = Path(directory) / "reviews.csv"
    csv_path.write_text(CSV_HEADER + csv_body, encoding="utf-8")
    themes_path = Path(directory) / "themes.json"
    themes_path.write_text(json.dumps(themes), encoding="utf-8")
    return csv_path, themes_path


class TestLoadReviews(unittest.TestCase):
    def test_row_without_url_dropped(self):
        with tempfile.TemporaryDirectory() as tmp:
            csv_path, _ = write_files(
                tmp,
                "App Store,https://contoh.test/1,2026-01-01,1,Terlalu mahal\n"
                "App Store,,2026-01-01,1,Tanpa tautan ini dibuang\n",
            )
            kept, dropped = reviews.load_reviews(csv_path)
            self.assertEqual(len(kept), 1)
            self.assertEqual(dropped, 1)

    def test_missing_columns_exits_2(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "reviews.csv"
            path.write_text("nama,isi\nx,y\n", encoding="utf-8")
            with self.assertRaises(SystemExit) as caught:
                reviews.load_reviews(path)
            self.assertEqual(caught.exception.code, 2)


class TestRatingWeight(unittest.TestCase):
    def test_empty_rating_is_neutral(self):
        # Rating kosong/0 bukan keluhan berat: bobot 1.0, bukan 2.0.
        self.assertEqual(reviews.rating_weight(0), 1.0)
        self.assertEqual(reviews.rating_weight(0.0), 1.0)

    def test_rating_scale(self):
        self.assertEqual(reviews.rating_weight(1), 2.0)
        self.assertEqual(reviews.rating_weight(2), 2.0)
        self.assertEqual(reviews.rating_weight(3), 1.5)
        self.assertEqual(reviews.rating_weight(4), 1.0)
        self.assertEqual(reviews.rating_weight(5), 1.0)


class TestSentiment(unittest.TestCase):
    def test_trial_testimonials_are_praise_not_complaints(self):
        # Data uji coba nyata: 3 testimoni SIAP GURU dari trial pertama.
        csv_path = ROOT / "trial-gurucerdas" / "replica" / "reviews.csv"
        themes_path = ROOT / "trial-gurucerdas" / "replica" / "themes.json"
        themes = reviews.load_themes(themes_path)
        kept, _ = reviews.load_reviews(csv_path)
        self.assertEqual(len(kept), 3)
        ranked, unmatched, praise, flagged = reviews.analyse(kept, themes)
        self.assertEqual(len(praise), 3)
        self.assertEqual(len(unmatched), 0)
        for theme in ranked:
            self.assertEqual(theme["count"], 0)

    def test_anti_cheat_praise_flagged_for_manual_review(self):
        csv_path = ROOT / "trial-gurucerdas" / "replica" / "reviews.csv"
        themes_path = ROOT / "trial-gurucerdas" / "replica" / "themes.json"
        themes = reviews.load_themes(themes_path)
        kept, _ = reviews.load_reviews(csv_path)
        _, _, _, flagged = reviews.analyse(kept, themes)
        self.assertEqual(len(flagged), 1)
        self.assertIn("tidak bisa berpindah tab", flagged[0]["text"])

    def test_mixed_review_still_counts_as_complaint(self):
        with tempfile.TemporaryDirectory() as tmp:
            csv_path, themes_path = write_files(
                tmp,
                "App Store,https://contoh.test/1,2026-01-01,2,"
                "Fitur ini sangat membantu tapi sering error\n",
            )
            themes = reviews.load_themes(themes_path)
            kept, _ = reviews.load_reviews(csv_path)
            ranked, _, praise, _ = reviews.analyse(kept, themes)
            bug = next(t for t in ranked if t["name"] == "bug")
            self.assertEqual(bug["count"], 1)
            self.assertEqual(len(praise), 0)

    def test_empty_rating_without_theme_not_unmatched(self):
        with tempfile.TemporaryDirectory() as tmp:
            csv_path, themes_path = write_files(
                tmp,
                "Situs,https://contoh.test/1,,,Tidak ada yang cocok di tema\n",
            )
            themes = reviews.load_themes(themes_path)
            kept, _ = reviews.load_reviews(csv_path)
            self.assertEqual(reviews.rating_weight(kept[0]["rating"]), 1.0)
            _, unmatched, _, _ = reviews.analyse(kept, themes)
            self.assertEqual(len(unmatched), 0)


class TestAnalyse(unittest.TestCase):
    def test_low_rating_weighs_more(self):
        with tempfile.TemporaryDirectory() as tmp:
            csv_path, themes_path = write_files(
                tmp,
                "App Store,https://contoh.test/1,2026-01-01,1,Harganya mahal sekali\n"
                "App Store,https://contoh.test/2,2026-01-01,5,Harganya oke\n",
            )
            themes = reviews.load_themes(themes_path)
            kept, _ = reviews.load_reviews(csv_path)
            ranked, _, _, _ = reviews.analyse(kept, themes)
            harga = next(t for t in ranked if t["name"] == "harga")
            self.assertEqual(harga["count"], 2)
            # bobot: rating 1 (2.0, baru x1.25) + rating 5 (1.0, baru x1.25)
            self.assertAlmostEqual(harga["weight"], 3.75, places=2)

    def test_thin_theme_flagged(self):
        with tempfile.TemporaryDirectory() as tmp:
            csv_path, themes_path = write_files(
                tmp,
                "App Store,https://contoh.test/1,2026-01-01,1,Aplikasi ini error terus\n",
            )
            themes = reviews.load_themes(themes_path)
            kept, _ = reviews.load_reviews(csv_path)
            ranked, _, _, _ = reviews.analyse(kept, themes)
            bug = next(t for t in ranked if t["name"] == "bug")
            self.assertTrue(bug["thin"])

    def test_unmatched_low_rating_listed(self):
        with tempfile.TemporaryDirectory() as tmp:
            csv_path, themes_path = write_files(
                tmp,
                "Reddit,https://contoh.test/9,2026-01-01,1,Tidak ada yang cocok di tema\n",
            )
            themes = reviews.load_themes(themes_path)
            kept, _ = reviews.load_reviews(csv_path)
            _, unmatched, _, _ = reviews.analyse(kept, themes)
            self.assertEqual(len(unmatched), 1)


class TestMain(unittest.TestCase):
    def test_out_writes_markdown(self):
        with tempfile.TemporaryDirectory() as tmp:
            csv_path, themes_path = write_files(
                tmp,
                "App Store,https://contoh.test/1,2026-01-01,1,Harganya mahal\n",
            )
            out = Path(tmp) / "feedback.md"
            code = reviews.main(
                [str(csv_path), "--themes", str(themes_path), "--out", str(out)]
            )
            self.assertEqual(code, 0)
            self.assertIn("harga", out.read_text(encoding="utf-8").lower())

    def test_empty_csv_returns_2(self):
        with tempfile.TemporaryDirectory() as tmp:
            csv_path = Path(tmp) / "reviews.csv"
            csv_path.write_text(CSV_HEADER, encoding="utf-8")
            self.assertEqual(reviews.main([str(csv_path)]), 2)

    def test_praise_and_negation_sections_in_output(self):
        csv_path = ROOT / "trial-gurucerdas" / "replica" / "reviews.csv"
        themes_path = ROOT / "trial-gurucerdas" / "replica" / "themes.json"
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "feedback.md"
            code = reviews.main(
                [str(csv_path), "--themes", str(themes_path), "--out", str(out)]
            )
            self.assertEqual(code, 0)
            text = out.read_text(encoding="utf-8")
            self.assertIn("Pujian (bukan keluhan)", text)
            self.assertIn("Cocok negasi", text)
            self.assertIn("tidak bisa berpindah tab", text)


if __name__ == "__main__":
    unittest.main()
