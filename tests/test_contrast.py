"""Tes untuk replica-design/contrast.py — ditulis dari spesifikasi, bukan disalin."""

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


contrast = load_module("contrast", ROOT / "replica-design" / "contrast.py")


def write_tokens(directory, data):
    path = Path(directory) / "tokens.json"
    path.write_text(json.dumps(data), encoding="utf-8")
    return path


class TestRatio(unittest.TestCase):
    def test_black_on_white_is_21(self):
        ratio = contrast.contrast_ratio((0, 0, 0), (255, 255, 255))
        self.assertAlmostEqual(ratio, 21.0, places=1)

    def test_same_color_is_1(self):
        ratio = contrast.contrast_ratio((100, 100, 100), (100, 100, 100))
        self.assertAlmostEqual(ratio, 1.0, places=2)

    def test_parse_short_hex(self):
        self.assertEqual(contrast.parse_hex("#fff"), (255, 255, 255))
        self.assertEqual(contrast.parse_hex("#000"), (0, 0, 0))

    def test_parse_invalid_hex_raises(self):
        with self.assertRaises(ValueError):
            contrast.parse_hex("#zzzzzz")


class TestMain(unittest.TestCase):
    def test_passing_pair_returns_0(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = write_tokens(
                tmp,
                {"pairs": [{"name": "teks", "foreground": "#000000",
                            "background": "#FFFFFF"}]},
            )
            self.assertEqual(contrast.main([str(path)]), 0)

    def test_failing_pair_returns_1(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = write_tokens(
                tmp,
                {"pairs": [{"name": "teks", "foreground": "#FFFFFF",
                            "background": "#FFFFFF"}]},
            )
            self.assertEqual(contrast.main([str(path)]), 1)

    def test_named_colors_resolved(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = write_tokens(
                tmp,
                {
                    "colors": {"text": "#1C1917", "background": "#FFFFFF"},
                    "pairs": [{"name": "teks", "foreground": "text",
                               "background": "background"}],
                },
            )
            self.assertEqual(contrast.main([str(path)]), 0)

    def test_min_ratio_flag(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = write_tokens(
                tmp,
                {"pairs": [{"name": "teks", "foreground": "#777777",
                            "background": "#FFFFFF"}]},
            )
            # #777 di putih rasionya ~4.5: lolos di 3.0, gagal di 4.5
            self.assertEqual(contrast.main([str(path), "--min-ratio", "3.0"]), 0)
            self.assertEqual(contrast.main([str(path)]), 1)

    def test_invalid_json_exits_2(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "tokens.json"
            path.write_text("{bukan json", encoding="utf-8")
            with self.assertRaises(SystemExit) as caught:
                contrast.main([str(path)])
            self.assertEqual(caught.exception.code, 2)


if __name__ == "__main__":
    unittest.main()
