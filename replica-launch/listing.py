#!/usr/bin/env python3
"""Cek draf listing toko aplikasi (App Store / Google Play).

Memeriksa: panjang judul, subjudul, deskripsi, dan kata kunci; klaim
ranking yang tidak berdasar di judul; dan nama aplikasi asli yang masih
tersisa di mana pun di listing. Batas karakter mengikuti batas umum toko
aplikasi dan bisa diubah lewat argumen.

Keluar dengan kode 1 bila ada masalah, 0 bila lolos. Hanya memakai
Python standard library dan tidak menyentuh network.

Contoh:
    python3 listing.py replica/launch/listing.json
    python3 listing.py listing.json --avoid "Nama Aplikasi Asli"
"""

import argparse
import json
import sys
from pathlib import Path

RANKING_CLAIMS = ("#1", "no. 1", "no 1", "nomor 1", "best", "terbaik",
                  "teratas", "number 1")


def load_listing(path):
    """Baca file listing JSON."""
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except OSError as exc:
        print(f"listing: tidak bisa membuka {path}: {exc}", file=sys.stderr)
        sys.exit(2)
    except json.JSONDecodeError as exc:
        print(f"listing: {path} bukan JSON yang valid: {exc}", file=sys.stderr)
        sys.exit(2)
    if not isinstance(data, dict):
        print("listing: isi file harus berupa objek JSON", file=sys.stderr)
        sys.exit(2)
    return data


def check_length(issues, label, value, limit):
    """Tambahkan issue bila teks melebihi batas (teks kosong juga dicatat)."""
    if not value:
        issues.append(f"{label} kosong")
    elif len(value) > limit:
        issues.append(
            f"{label} terlalu panjang: {len(value)} karakter "
            f"(batas {limit})"
        )


def check_listing(data, avoid, limits):
    """Jalankan semua cek, kembalikan daftar masalah."""
    issues = []
    title = str(data.get("title") or "")
    subtitle = str(data.get("subtitle") or "")
    description = str(data.get("description") or "")
    keywords = str(data.get("keywords") or "")
    check_length(issues, "Judul", title, limits["title"])
    check_length(issues, "Subjudul", subtitle, limits["subtitle"])
    check_length(issues, "Deskripsi", description, limits["description"])
    check_length(issues, "Kata kunci", keywords, limits["keywords"])
    lowered_title = title.lower()
    for claim in RANKING_CLAIMS:
        if claim in lowered_title:
            issues.append(
                f"Judul mengandung klaim ranking '{claim}' tanpa bukti"
            )
    terms = list(data.get("avoid") or []) + list(avoid)
    combined = {
        "judul": title,
        "subjudul": subtitle,
        "deskripsi": description,
        "kata kunci": keywords,
    }
    for term in terms:
        if not str(term).strip():
            continue
        for label, text in combined.items():
            if str(term).lower() in text.lower():
                issues.append(
                    f"Nama aplikasi asli '{term}' masih ada di {label}"
                )
    return issues


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Cek draf listing toko aplikasi."
    )
    parser.add_argument("listing_path", help="path ke file listing JSON")
    parser.add_argument(
        "--avoid",
        action="append",
        default=[],
        help="nama aplikasi asli yang tidak boleh muncul (boleh diulang)",
    )
    parser.add_argument(
        "--max-title", type=int, default=30, help="batas karakter judul"
    )
    parser.add_argument(
        "--max-subtitle", type=int, default=30, help="batas karakter subjudul"
    )
    parser.add_argument(
        "--max-description",
        type=int,
        default=4000,
        help="batas karakter deskripsi",
    )
    parser.add_argument(
        "--max-keywords",
        type=int,
        default=100,
        help="batas karakter kata kunci",
    )
    args = parser.parse_args(argv)

    data = load_listing(args.listing_path)
    limits = {
        "title": args.max_title,
        "subtitle": args.max_subtitle,
        "description": args.max_description,
        "keywords": args.max_keywords,
    }
    issues = check_listing(data, args.avoid, limits)
    if issues:
        print(f"Listing: {len(issues)} masalah ditemukan:")
        for issue in issues:
            print(f"  - {issue}")
        return 1
    print("Listing lolos: tidak ada masalah ditemukan.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
