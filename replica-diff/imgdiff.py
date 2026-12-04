#!/usr/bin/env python3
"""Bandingkan layout dua screenshot PNG lewat edge map.

Kedua gambar diubah menjadi peta tepi (edge map) dari luminance-nya,
sehingga warna diabaikan: yang dibandingkan adalah posisi dan ukuran
elemen, bukan warna. Hasilnya adalah persentase piksel tepi yang berbeda,
dipecah per region grid, plus gambar diff bila diminta.

Hanya memakai Python standard library (struct, zlib) dan tidak menyentuh
network. Mendukung PNG 8-bit non-interlaced dengan tipe warna grayscale,
RGB, grayscale+alpha, atau RGBA.

Contoh:
    python3 imgdiff.py original.png clone.png
    python3 imgdiff.py original.png clone.png --out diff.png --grid 4
"""

import argparse
import struct
import sys
import zlib
from pathlib import Path


def _unfilter(filter_type, row, prev, bpp):
    """Kembalikan satu baris scanline setelah filter PNG dibalik."""
    out = bytearray(row)
    if filter_type == 0:
        return out
    if filter_type == 1:  # Sub
        for i in range(bpp, len(out)):
            out[i] = (out[i] + out[i - bpp]) & 0xFF
    elif filter_type == 2:  # Up
        for i in range(len(out)):
            out[i] = (out[i] + prev[i]) & 0xFF
    elif filter_type == 3:  # Average
        for i in range(len(out)):
            left = out[i - bpp] if i >= bpp else 0
            up = prev[i]
            out[i] = (out[i] + (left + up) // 2) & 0xFF
    elif filter_type == 4:  # Paeth
        for i in range(len(out)):
            left = out[i - bpp] if i >= bpp else 0
            up = prev[i]
            up_left = prev[i - bpp] if i >= bpp else 0
            pred = _paeth(left, up, up_left)
            out[i] = (out[i] + pred) & 0xFF
    else:
        raise ValueError(f"tipe filter PNG tidak dikenal: {filter_type}")
    return out


def _paeth(left, up, up_left):
    """Prediktor Paeth sesuai spesifikasi PNG."""
    estimate = left + up - up_left
    dist_left = abs(estimate - left)
    dist_up = abs(estimate - up)
    dist_up_left = abs(estimate - up_left)
    if dist_left <= dist_up and dist_left <= dist_up_left:
        return left
    if dist_up <= dist_up_left:
        return up
    return up_left


def read_png_luminance(path):
    """Baca PNG, kembalikan (lebar, tinggi, luminance) sebagai float 0-255."""
    try:
        data = Path(path).read_bytes()
    except OSError as exc:
        print(f"imgdiff: tidak bisa membuka {path}: {exc}", file=sys.stderr)
        sys.exit(2)
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        print(f"imgdiff: {path} bukan file PNG", file=sys.stderr)
        sys.exit(2)
    pos = 8
    width = height = None
    bit_depth = None
    color_type = None
    interlace = None
    idat = bytearray()
    while pos < len(data):
        if pos + 8 > len(data):
            break
        length = struct.unpack(">I", data[pos:pos + 4])[0]
        kind = data[pos + 4:pos + 8]
        chunk = data[pos + 8:pos + 8 + length]
        if kind == b"IHDR":
            width, height, bit_depth, color_type = struct.unpack(
                ">IIBB", chunk[:10]
            )
            interlace = chunk[12]
        elif kind == b"IDAT":
            idat.extend(chunk)
        elif kind == b"IEND":
            break
        pos += 12 + length
    if width is None:
        print(f"imgdiff: {path} tidak punya chunk IHDR", file=sys.stderr)
        sys.exit(2)
    if bit_depth != 8:
        print(
            f"imgdiff: {path} memakai bit depth {bit_depth}, hanya 8 yang "
            "didukung",
            file=sys.stderr,
        )
        sys.exit(2)
    if interlace != 0:
        print(
            f"imgdiff: {path} memakai interlace, hanya non-interlaced yang "
            "didukung",
            file=sys.stderr,
        )
        sys.exit(2)
    channels = {0: 1, 2: 3, 4: 2, 6: 4}.get(color_type)
    if channels is None:
        print(
            f"imgdiff: {path} memakai tipe warna {color_type} yang tidak "
            "didukung",
            file=sys.stderr,
        )
        sys.exit(2)
    try:
        raw = zlib.decompress(bytes(idat))
    except zlib.error as exc:
        print(f"imgdiff: {path} gagal didekompresi: {exc}", file=sys.stderr)
        sys.exit(2)
    stride = width * channels
    luminance = []
    prev = bytearray(stride)
    offset = 0
    for _y in range(height):
        filter_type = raw[offset]
        offset += 1
        row = _unfilter(filter_type, raw[offset:offset + stride], prev, channels)
        offset += stride
        prev = row
        for x in range(width):
            pixel = row[x * channels:(x + 1) * channels]
            if channels == 1:
                luminance.append(float(pixel[0]))
            elif channels == 2:
                luminance.append(float(pixel[0]))
            else:
                luminance.append(
                    0.299 * pixel[0] + 0.587 * pixel[1] + 0.114 * pixel[2]
                )
    return width, height, luminance


def edge_map(width, height, luminance, threshold=40.0):
    """Peta tepi boolean dari gradien luminance ke kanan dan ke bawah."""
    edges = [False] * (width * height)
    for y in range(height):
        for x in range(width):
            index = y * width + x
            current = luminance[index]
            grad_x = (
                abs(luminance[index + 1] - current) if x + 1 < width else 0.0
            )
            grad_y = (
                abs(luminance[index + width] - current)
                if y + 1 < height
                else 0.0
            )
            edges[index] = (grad_x + grad_y) > threshold
    return edges


def write_diff_png(path, width, height, edges_a, edges_b):
    """Tulis PNG diff: hijau = tepi cocok, merah = tepi berbeda."""
    raw = bytearray()
    for y in range(height):
        raw.append(0)  # filter: none
        for x in range(width):
            index = y * width + x
            if edges_a[index] and edges_b[index]:
                raw.extend((0, 200, 0))
            elif edges_a[index] != edges_b[index]:
                raw.extend((220, 0, 0))
            else:
                raw.extend((40, 40, 40))
    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    chunks = b""
    for kind, payload in (
        (b"IHDR", ihdr),
        (b"IDAT", zlib.compress(bytes(raw))),
        (b"IEND", b""),
    ):
        chunks += struct.pack(">I", len(payload)) + kind + payload
        chunks += struct.pack(">I", zlib.crc32(kind + payload) & 0xFFFFFFFF)
    Path(path).write_bytes(b"\x89PNG\r\n\x1a\n" + chunks)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Bandingkan layout dua screenshot PNG lewat edge map."
    )
    parser.add_argument("original", help="screenshot aplikasi asli (PNG)")
    parser.add_argument("clone", help="screenshot clone (PNG)")
    parser.add_argument("--out", help="tulis gambar diff ke path ini (PNG)")
    parser.add_argument(
        "--grid",
        type=int,
        default=4,
        help="jumlah region per sisi untuk laporan per region (default: 4)",
    )
    parser.add_argument(
        "--threshold",
        type=float,
        default=40.0,
        help="ambang gradien luminance untuk dianggap tepi (default: 40)",
    )
    args = parser.parse_args(argv)
    if args.grid < 1:
        print("imgdiff: --grid harus minimal 1", file=sys.stderr)
        return 2

    width_a, height_a, lum_a = read_png_luminance(args.original)
    width_b, height_b, lum_b = read_png_luminance(args.clone)
    if (width_a, height_a) != (width_b, height_b):
        print(
            f"imgdiff: ukuran berbeda ({width_a}x{height_a} vs "
            f"{width_b}x{height_b}) — samakan viewport screenshot dulu",
            file=sys.stderr,
        )
        return 2

    edges_a = edge_map(width_a, height_a, lum_a, args.threshold)
    edges_b = edge_map(width_b, height_b, lum_b, args.threshold)
    total = width_a * height_a
    differing = sum(1 for a, b in zip(edges_a, edges_b) if a != b)
    overall = differing / total * 100.0
    print(
        f"Layout diff: {overall:.1f}% piksel tepi berbeda "
        f"({differing} dari {total})"
    )
    grid = args.grid
    cell_w = max(1, width_a // grid)
    cell_h = max(1, height_a // grid)
    for gy in range(grid):
        for gx in range(grid):
            count = 0
            diff = 0
            for y in range(gy * cell_h, min((gy + 1) * cell_h, height_a)):
                for x in range(gx * cell_w, min((gx + 1) * cell_w, width_a)):
                    index = y * width_a + x
                    count += 1
                    if edges_a[index] != edges_b[index]:
                        diff += 1
            if count:
                print(
                    f"  region ({gx},{gy}): "
                    f"{diff / count * 100.0:.1f}% berbeda"
                )
    if args.out:
        write_diff_png(args.out, width_a, height_a, edges_a, edges_b)
        print(f"Gambar diff ditulis ke {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
