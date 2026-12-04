#!/usr/bin/env python3
"""Cek kontras WCAG dari token desain (tokens.json).

File token diharapkan berisi daftar pasangan warna, masing-masing dengan
nama, foreground, dan background. Warna boleh ditulis sebagai hex
(#RRGGBB atau #RGB) atau sebagai nama kunci di dalam objek "colors" di
file yang sama.

Standar yang dipakai: teks normal minimal rasio 4.5 (WCAG AA), teks
besar minimal 3.0. Rasio 7.0 ke atas adalah AAA.

Keluar dengan kode 1 bila ada pasangan yang gagal AA normal, 0 bila
semua lolos. Hanya memakai Python standard library dan tidak menyentuh
network.

Contoh:
    python3 contrast.py replica/design/tokens.json
    python3 contrast.py tokens.json --min-ratio 3.0
"""

import argparse
import json
import sys
from pathlib import Path


def parse_hex(value):
    """Ubah '#RRGGBB' atau '#RGB' menjadi tuple (r, g, b) 0-255."""
    text = value.strip().lstrip("#")
    if len(text) == 3:
        text = "".join(char * 2 for char in text)
    if len(text) != 6:
        raise ValueError(f"warna '{value}' bukan hex yang valid")
    try:
        return tuple(int(text[i:i + 2], 16) for i in (0, 2, 4))
    except ValueError:
        raise ValueError(f"warna '{value}' bukan hex yang valid") from None


def relative_luminance(rgb):
    """Luminance relatif WCAG dari tuple (r, g, b) 0-255."""

    def channel(value):
        value = value / 255.0
        if value <= 0.03928:
            return value / 12.92
        return ((value + 0.055) / 1.055) ** 2.4

    red, green, blue = (channel(c) for c in rgb)
    return 0.2126 * red + 0.7152 * green + 0.0722 * blue


def contrast_ratio(fg_rgb, bg_rgb):
    """Rasio kontras WCAG antara dua warna."""
    light = relative_luminance(fg_rgb)
    dark = relative_luminance(bg_rgb)
    lighter, darker = max(light, dark), min(light, dark)
    return (lighter + 0.05) / (darker + 0.05)


def resolve_color(value, colors):
    """Selesaikan nilai warna: hex langsung, atau nama dari colors."""
    text = str(value).strip()
    if text.startswith("#"):
        return parse_hex(text)
    if text in colors:
        return parse_hex(colors[text])
    raise ValueError(f"warna '{value}' tidak ditemukan di colors dan bukan hex")


def load_pairs(path):
    """Baca tokens.json, kembalikan daftar pasangan (nama, fg, bg)."""
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except OSError as exc:
        print(f"contrast: tidak bisa membuka {path}: {exc}", file=sys.stderr)
        sys.exit(2)
    except json.JSONDecodeError as exc:
        print(f"contrast: {path} bukan JSON yang valid: {exc}", file=sys.stderr)
        sys.exit(2)
    if not isinstance(data, dict) or "pairs" not in data:
        print(
            "contrast: tokens.json harus berisi objek dengan kunci 'pairs'",
            file=sys.stderr,
        )
        sys.exit(2)
    colors = data.get("colors") or {}
    pairs = []
    for entry in data["pairs"]:
        if isinstance(entry, dict):
            name = entry.get("name") or (
                f"{entry.get('foreground')} di {entry.get('background')}"
            )
            try:
                foreground = resolve_color(entry["foreground"], colors)
                background = resolve_color(entry["background"], colors)
            except (KeyError, ValueError) as exc:
                print(f"contrast: pasangan '{name}': {exc}", file=sys.stderr)
                sys.exit(2)
            pairs.append((name, foreground, background))
        elif isinstance(entry, (list, tuple)) and len(entry) == 2:
            try:
                foreground = resolve_color(entry[0], colors)
                background = resolve_color(entry[1], colors)
            except (KeyError, ValueError) as exc:
                print(f"contrast: pasangan {entry}: {exc}", file=sys.stderr)
                sys.exit(2)
            pairs.append((f"{entry[0]} di {entry[1]}", foreground, background))
        else:
            print(
                "contrast: setiap pasangan harus berupa objek "
                "{name, foreground, background} atau [fg, bg]",
                file=sys.stderr,
            )
            sys.exit(2)
    if not pairs:
        print("contrast: tidak ada pasangan warna untuk dicek", file=sys.stderr)
        sys.exit(2)
    return pairs


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Cek kontras WCAG dari tokens.json."
    )
    parser.add_argument("tokens_path", help="path ke tokens.json")
    parser.add_argument(
        "--min-ratio",
        type=float,
        default=4.5,
        help="rasio minimal untuk lolos (default: 4.5, standar AA teks normal)",
    )
    args = parser.parse_args(argv)

    pairs = load_pairs(args.tokens_path)
    failed = 0
    for name, foreground, background in pairs:
        ratio = contrast_ratio(foreground, background)
        if ratio >= 7.0:
            verdict = "AAA"
        elif ratio >= args.min_ratio:
            verdict = "lolos"
        else:
            verdict = "GAGAL"
            failed += 1
        print(f"  {name}: {ratio:.2f} — {verdict}")
    print(
        f"Kontras: {len(pairs) - failed} dari {len(pairs)} pasangan lolos "
        f"(minimal {args.min_ratio})"
    )
    if failed:
        print("Perbaiki pasangan yang gagal sebelum build.")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
