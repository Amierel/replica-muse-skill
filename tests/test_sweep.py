"""Tes untuk replica-brand/sweep.py — ditulis dari spesifikasi, bukan disalin."""

import importlib.util
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


sweep = load_module("sweep", ROOT / "replica-brand" / "sweep.py")


class TestSweep(unittest.TestCase):
    def test_clean_directory_returns_0(self):
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "app.py").write_text("print('halo')\n", encoding="utf-8")
            self.assertEqual(sweep.main([tmp, "--avoid", "NamaAsli"]), 0)

    def test_plain_mention_found(self):
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "app.py").write_text(
                "# dibuat meniru NamaAsli\n", encoding="utf-8"
            )
            self.assertEqual(sweep.main([tmp, "--avoid", "NamaAsli"]), 1)

    def test_identifier_embedding_found(self):
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "code.js").write_text(
                "const NamaAsliEmbed = true;\n", encoding="utf-8"
            )
            self.assertEqual(sweep.main([tmp, "--avoid", "Nama Asli"]), 1)

    def test_case_insensitive(self):
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "a.txt").write_text("asliapp.com\n", encoding="utf-8")
            self.assertEqual(sweep.main([tmp, "--avoid", "AsliApp.com"]), 1)

    def test_terms_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            terms = Path(tmp) / "terms.txt"
            terms.write_text("NamaAsli\nasliapp.com\n", encoding="utf-8")
            (Path(tmp) / "a.txt").write_text("kunjungi asliapp.com\n", encoding="utf-8")
            self.assertEqual(
                sweep.main([tmp, "--terms-file", str(terms)]), 1
            )

    def test_git_directory_skipped(self):
        with tempfile.TemporaryDirectory() as tmp:
            git_dir = Path(tmp) / ".git"
            git_dir.mkdir()
            (git_dir / "config").write_text("NamaAsli\n", encoding="utf-8")
            self.assertEqual(sweep.main([tmp, "--avoid", "NamaAsli"]), 0)

    def test_no_terms_exits_2(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(SystemExit) as caught:
                sweep.main([tmp])
            self.assertEqual(caught.exception.code, 2)

    def test_missing_path_returns_2(self):
        self.assertEqual(
            sweep.main(["/tmp/tidak-ada-folder-xyz", "--avoid", "NamaAsli"]), 2
        )


if __name__ == "__main__":
    unittest.main()
