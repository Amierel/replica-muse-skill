"""Tes untuk replica-diff/imgdiff.py — ditulis dari spesifikasi, bukan disalin."""

import importlib.util
import struct
import tempfile
import unittest
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


imgdiff = load_module("imgdiff", ROOT / "replica-diff" / "imgdiff.py")


def write_png(path, width, height, pixels):
    """Tulis PNG RGB 8-bit non-interlaced (pixels: daftar (r,g,b) per baris)."""
    raw = bytearray()
    for y in range(height):
        raw.append(0)
        for x in range(width):
            raw.extend(pixels[y * width + x])

    def chunk(kind, payload):
        return (
            struct.pack(">I", len(payload))
            + kind
            + payload
            + struct.pack(">I", zlib.crc32(kind + payload) & 0xFFFFFFFF)
        )

    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    data = b"\x89PNG\r\n\x1a\n"
    data += chunk(b"IHDR", ihdr)
    data += chunk(b"IDAT", zlib.compress(bytes(raw)))
    data += chunk(b"IEND", b"")
    Path(path).write_bytes(data)


def solid(width, height, color):
    return [color] * (width * height)


def half_split(width, height):
    """Kiri hitam, kanan putih — ada tepi vertikal di tengah."""
    pixels = []
    for _y in range(height):
        for x in range(width):
            pixels.append((0, 0, 0) if x < width // 2 else (255, 255, 255))
    return pixels


class TestReadPng(unittest.TestCase):
    def test_solid_white_luminance(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "a.png"
            write_png(path, 4, 3, solid(4, 3, (255, 255, 255)))
            width, height, lum = imgdiff.read_png_luminance(path)
            self.assertEqual((width, height), (4, 3))
            self.assertTrue(all(value == 255.0 for value in lum))

    def test_not_a_png_exits_2(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "a.png"
            path.write_bytes(b"bukan png")
            with self.assertRaises(SystemExit) as caught:
                imgdiff.read_png_luminance(path)
            self.assertEqual(caught.exception.code, 2)


class TestEdgeMap(unittest.TestCase):
    def test_solid_has_no_edges(self):
        edges = imgdiff.edge_map(4, 4, [128.0] * 16)
        self.assertFalse(any(edges))

    def test_sharp_step_has_edge(self):
        lum = [0.0, 0.0, 255.0, 255.0] * 4
        edges = imgdiff.edge_map(4, 4, lum)
        self.assertTrue(any(edges))


class TestMain(unittest.TestCase):
    def test_identical_images_diff_zero(self):
        with tempfile.TemporaryDirectory() as tmp:
            a = Path(tmp) / "a.png"
            b = Path(tmp) / "b.png"
            write_png(a, 8, 8, half_split(8, 8))
            write_png(b, 8, 8, half_split(8, 8))
            self.assertEqual(imgdiff.main([str(a), str(b)]), 0)

    def test_different_layout_diff_positive(self):
        import io
        from contextlib import redirect_stdout

        with tempfile.TemporaryDirectory() as tmp:
            a = Path(tmp) / "a.png"
            b = Path(tmp) / "b.png"
            write_png(a, 8, 8, half_split(8, 8))
            write_png(b, 8, 8, solid(8, 8, (255, 255, 255)))
            buffer = io.StringIO()
            with redirect_stdout(buffer):
                code = imgdiff.main([str(a), str(b)])
            self.assertEqual(code, 0)
            self.assertIn("Layout diff:", buffer.getvalue())
            percent = float(buffer.getvalue().split(":")[1].split("%")[0])
            self.assertGreater(percent, 0.0)

    def test_different_sizes_returns_2(self):
        with tempfile.TemporaryDirectory() as tmp:
            a = Path(tmp) / "a.png"
            b = Path(tmp) / "b.png"
            write_png(a, 8, 8, solid(8, 8, (0, 0, 0)))
            write_png(b, 4, 4, solid(4, 4, (0, 0, 0)))
            self.assertEqual(imgdiff.main([str(a), str(b)]), 2)

    def test_out_writes_png(self):
        with tempfile.TemporaryDirectory() as tmp:
            a = Path(tmp) / "a.png"
            b = Path(tmp) / "b.png"
            out = Path(tmp) / "diff.png"
            write_png(a, 8, 8, half_split(8, 8))
            write_png(b, 8, 8, half_split(8, 8))
            self.assertEqual(imgdiff.main([str(a), str(b), "--out", str(out)]), 0)
            self.assertTrue(out.exists())
            self.assertEqual(out.read_bytes()[:8], b"\x89PNG\r\n\x1a\n")


if __name__ == "__main__":
    unittest.main()
