#!/usr/bin/env python3
"""Kelompokkan review pengguna ke tema dan ranking keluhannya.

Membaca reviews.csv (kolom: source,url,date,rating,text) dan themes.json
(daftar tema beserta kata kunci). Baris tanpa URL dibuang — setiap
kutipan yang dilaporkan harus bisa ditautkan ke sumbernya. Rating
rendah diberi bobot lebih, begitu juga review yang lebih baru.

Keluar dengan kode 0 bila berhasil. Hanya memakai Python standard
library dan tidak menyentuh network.

Contoh:
    python3 reviews.py replica/reviews.csv
    python3 reviews.py replica/reviews.csv --themes themes.json --out replica/feedback.md
"""

import argparse
import csv
import json
import sys
from collections import defaultdict
from datetime import date
from pathlib import Path

RATING_WEIGHTS = ((2, 2.0), (3, 1.5), (5, 1.0))


def rating_weight(rating):
    """Bobot berdasarkan rating: 1-2 = 2.0, 3 = 1.5, 4-5 = 1.0."""
    for limit, weight in RATING_WEIGHTS:
        if rating <= limit:
            return weight
    return 1.0


def parse_date(text):
    """Ubah 'YYYY-MM-DD' menjadi date, atau None bila tidak valid."""
    try:
        year, month, day = (int(part) for part in text.strip().split("-"))
        return date(year, month, day)
    except (ValueError, AttributeError):
        return None


def load_themes(path):
    """Baca themes.json, kembalikan daftar (nama, [kata kunci])."""
    if path is None:
        return []
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except OSError as exc:
        print(f"reviews: tidak bisa membuka {path}: {exc}", file=sys.stderr)
        sys.exit(2)
    except json.JSONDecodeError as exc:
        print(f"reviews: {path} bukan JSON yang valid: {exc}", file=sys.stderr)
        sys.exit(2)
    themes = []
    for entry in data.get("themes", []):
        name = entry.get("name", "").strip()
        keywords = [word.lower() for word in entry.get("keywords", [])]
        if name and keywords:
            themes.append((name, keywords))
    return themes


def load_reviews(path):
    """Baca reviews.csv. Kembalikan (review yang dipakai, jumlah dibuang)."""
    try:
        handle = Path(path).open(newline="", encoding="utf-8")
    except OSError as exc:
        print(f"reviews: tidak bisa membuka {path}: {exc}", file=sys.stderr)
        sys.exit(2)
    with handle:
        reader = csv.DictReader(handle)
        required = {"source", "url", "text"}
        if reader.fieldnames is None or not required.issubset(
            {name.strip() for name in reader.fieldnames}
        ):
            print(
                "reviews: reviews.csv harus punya kolom source, url, dan text",
                file=sys.stderr,
            )
            sys.exit(2)
        kept = []
        dropped = 0
        for raw in reader:
            url = (raw.get("url") or "").strip()
            text = (raw.get("text") or "").strip()
            if not url or not text:
                dropped += 1
                continue
            try:
                rating = float(raw.get("rating") or 0)
            except ValueError:
                rating = 0
            kept.append(
                {
                    "source": (raw.get("source") or "").strip() or "(tanpa sumber)",
                    "url": url,
                    "date": parse_date(raw.get("date") or ""),
                    "rating": rating,
                    "text": text,
                }
            )
    return kept, dropped


def analyse(reviews, themes):
    """Kelompokkan review ke tema, hitung bobot dan tandai tema tipis."""
    newest = max(
        (review["date"] for review in reviews if review["date"]), default=None
    )
    buckets = {name: [] for name, _ in themes}
    unmatched_low = []
    for review in reviews:
        weight = rating_weight(review["rating"])
        if (
            newest is not None
            and review["date"] is not None
            and (newest - review["date"]).days <= 180
        ):
            weight *= 1.25
        review = dict(review, weight=weight)
        lowered = review["text"].lower()
        matched = False
        for name, keywords in themes:
            if any(word in lowered for word in keywords):
                buckets[name].append(review)
                matched = True
        if not matched and review["rating"] <= 2:
            unmatched_low.append(review)
    ranked = []
    for name, items in buckets.items():
        sources = {item["source"] for item in items}
        total_weight = sum(item["weight"] for item in items)
        thin = len(items) < 3 or len(sources) < 2
        ranked.append(
            {
                "name": name,
                "count": len(items),
                "sources": sorted(sources),
                "weight": round(total_weight, 2),
                "thin": thin,
                "quotes": items[:2],
            }
        )
    ranked.sort(key=lambda item: item["weight"], reverse=True)
    return ranked, unmatched_low


def render_markdown(total, dropped, ranked, unmatched_low):
    """Susun laporan markdown dari hasil analisis."""
    lines = ["# Feedback pengguna", ""]
    lines.append(
        f"Total review dibaca: {total} (dipakai {total - dropped}, "
        f"dibuang {dropped} karena tanpa URL atau tanpa teks)."
    )
    lines.append("")
    lines.append("## Tema keluhan (terurut)")
    lines.append("")
    for theme in ranked:
        thin = " — TIPIS (sampel kecil, jangan disajikan sebagai tren)" \
            if theme["thin"] else ""
        lines.append(
            f"### {theme['name']} — {theme['count']} review, "
            f"{len(theme['sources'])} sumber, bobot {theme['weight']}{thin}"
        )
        lines.append("")
        for quote in theme["quotes"]:
            lines.append(
                f"> \"{quote['text']}\" — {quote['source']}, {quote['url']}"
            )
        lines.append("")
    if unmatched_low:
        lines.append("## Rating rendah yang tidak masuk tema mana pun")
        lines.append("")
        lines.append("Baca daftar ini dengan tangan — sering kali ini bagian terbaik.")
        lines.append("")
        for review in unmatched_low[:10]:
            lines.append(
                f"- Rating {review['rating']:g}: \"{review['text']}\" — "
                f"{review['source']}, {review['url']}"
            )
        lines.append("")
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Kelompokkan review ke tema dan ranking keluhannya."
    )
    parser.add_argument("csv_path", help="path ke reviews.csv")
    parser.add_argument(
        "--themes", default=None, help="path ke themes.json (opsional)"
    )
    parser.add_argument(
        "--out", default=None, help="tulis laporan markdown ke file ini"
    )
    args = parser.parse_args(argv)

    themes = load_themes(args.themes)
    reviews, dropped = load_reviews(args.csv_path)
    if not reviews:
        print("reviews: tidak ada review yang bisa dipakai", file=sys.stderr)
        return 2
    ranked, unmatched_low = analyse(reviews, themes)
    report = render_markdown(len(reviews) + dropped, dropped, ranked, unmatched_low)
    if args.out:
        try:
            Path(args.out).write_text(report, encoding="utf-8")
        except OSError as exc:
            print(f"reviews: tidak bisa menulis {args.out}: {exc}", file=sys.stderr)
            return 2
        print(f"Laporan ditulis ke {args.out}")
    else:
        print(report)
    return 0


if __name__ == "__main__":
    sys.exit(main())
