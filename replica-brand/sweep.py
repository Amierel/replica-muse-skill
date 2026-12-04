#!/usr/bin/env python3
"""Sapu codebase dari nama, domain, atau warna aplikasi asli.

Mencari istilah yang dihindari di semua file teks di bawah sebuah folder,
termasuk yang tersembunyi di dalam nama identifier (misalnya
"NamaAplikasiEmbed" tetap ketahuan karena pencarian juga dilakukan pada
teks yang dinormalisasi: huruf kecil, tanpa pemisah).

Keluar dengan kode 1 bila ada temuan, 0 bila bersih. Deploy tidak boleh
jalan selama masih ada temuan. Hanya memakai Python standard library
dan tidak menyentuh network.

Contoh:
    python3 sweep.py . --avoid "Nama Aplikasi Asli" --avoid "asliapp.com"
    python3 sweep.py src/ --terms-file terms.txt
"""

import argparse
import re
import sys
from pathlib import Path

SKIP_DIRS = {".git", "__pycache__", "node_modules", ".venv", "venv", ".cache"}
MAX_SNIPPET = 120


def normalise(text):
    """Huruf kecil, buang semua karakter non-alfanumerik."""
    return re.sub(r"[^a-z0-9]+", "", text.lower())


def load_terms(args):
    """Kumpulkan istilah dari --avoid dan --terms-file."""
    terms = [term for term in args.avoid if term.strip()]
    if args.terms_file:
        try:
            lines = Path(args.terms_file).read_text(encoding="utf-8").splitlines()
        except OSError as exc:
            print(
                f"sweep: tidak bisa membuka {args.terms_file}: {exc}",
                file=sys.stderr,
            )
            sys.exit(2)
        terms.extend(line.strip() for line in lines if line.strip())
    if not terms:
        print(
            "sweep: tidak ada istilah yang dicari — pakai --avoid atau "
            "--terms-file",
            file=sys.stderr,
        )
        sys.exit(2)
    return terms


def is_text_file(path):
    """Perkiraan file teks: bisa dibaca sebagai UTF-8 dan tanpa byte nol."""
    try:
        chunk = path.read_bytes()[:8192]
    except OSError:
        return False
    if b"\x00" in chunk:
        return False
    try:
        chunk.decode("utf-8")
    except UnicodeDecodeError:
        return False
    return True


def scan_file(path, terms, normalised_terms):
    """Cari istilah di satu file, kembalikan daftar temuan."""
    findings = []
    try:
        lines = path.read_text(encoding="utf-8", errors="ignore").splitlines()
    except OSError:
        return findings
    for number, line in enumerate(lines, start=1):
        lowered = line.lower()
        normalised = normalise(line)
        for term, normalised_term in zip(terms, normalised_terms):
            if term.lower() in lowered or (
                len(normalised_term) >= 4 and normalised_term in normalised
            ):
                snippet = line.strip()[:MAX_SNIPPET]
                findings.append((number, term, snippet))
                break
    return findings


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Sapu codebase dari nama/domain aplikasi asli."
    )
    parser.add_argument(
        "path", nargs="?", default=".", help="folder yang disapu (default: .)"
    )
    parser.add_argument(
        "--avoid",
        action="append",
        default=[],
        help="istilah yang tidak boleh muncul (boleh diulang)",
    )
    parser.add_argument(
        "--terms-file", default=None, help="file berisi satu istilah per baris"
    )
    args = parser.parse_args(argv)

    terms = load_terms(args)
    normalised_terms = [normalise(term) for term in terms]
    root = Path(args.path)
    if not root.exists():
        print(f"sweep: path {args.path} tidak ditemukan", file=sys.stderr)
        return 2

    files = [root] if root.is_file() else sorted(root.rglob("*"))
    total_findings = 0
    for path in files:
        if path.is_dir():
            continue
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        if not is_text_file(path):
            continue
        for number, term, snippet in scan_file(path, terms, normalised_terms):
            print(f"{path}:{number}: istilah '{term}': {snippet}")
            total_findings += 1

    if total_findings:
        print(
            f"Sweep: {total_findings} temuan — bersihkan dulu sebelum deploy."
        )
        return 1
    print("Sweep bersih: tidak ada istilah yang dihindari ditemukan.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
