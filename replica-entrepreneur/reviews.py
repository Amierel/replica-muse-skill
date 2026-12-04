#!/usr/bin/env python3
"""Kelompokkan review pengguna ke tema dan ranking keluhannya.

Membaca reviews.csv (kolom: source,url,date,rating,text) dan themes.json
(daftar tema beserta kata kunci). Baris tanpa URL dibuang — setiap
kutipan yang dilaporkan harus bisa ditautkan ke sumbernya. Rating
rendah diberi bobot lebih, begitu juga review yang lebih baru. Rating
kosong/0 diberi bobot netral 1.0.

Sentimen: baris yang mengandung kata positif (membantu, akurat,
efektif, presisi, terbukti, dan sejenisnya) dan tidak cocok dengan tema
keluhan mana pun dilaporkan sebagai pujian, bukan keluhan. Kata negasi
("tidak bisa", "gagal") dalam kalimat yang juga memuji — mis. pujian
untuk fitur anti-curang "tidak bisa berpindah tab" — tidak dihitung
sebagai keluhan, tapi barisnya ditandai untuk ditinjau manual.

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

# Kata yang menandai pujian. Baris yang mengandung kata ini dan tidak
# mengandung kata keluhan apa pun dikelompokkan sebagai pujian, bukan
# keluhan (lihat is_praise). Daftar ini sengaja pendek dan eksplisit:
# kata baru ditambah hanya setelah terlihat di review nyata.
POSITIVE_WORDS = (
    "membantu",
    "akurat",
    "efektif",
    "presisi",
    "terbukti",
    "bagus",
    "cepat",
    "mudah",
    "puas",
)

# Kata keluhan generik (Bahasa Indonesia + Inggris). Dipakai untuk
# membedakan pujian dari keluhan — kata kunci tema di themes.json bisa
# saja berupa kata topik netral ("soal", "format", "cetak"), jadi tema
# saja tidak cukup untuk memutuskan suatu baris itu keluhan.
COMPLAINT_WORDS = (
    "mahal",
    "expensive",
    "lambat",
    "lemot",
    "slow",
    "lag",
    "loading",
    "error",
    "bug",
    "crash",
    "gagal",
    "tidak bisa",
    "tidak dapat",
    "rusak",
    "fail",
    "bingung",
    "ribet",
    "sulit",
    "complicated",
    "confusing",
    "jelek",
    "buruk",
    "kecewa",
    "mengecewakan",
    "kurang",
    "tidak ada",
    "missing",
    "tidak dibalas",
)

# Kata kunci negasi. Bila muncul dalam kalimat yang juga mengandung kata
# positif (mis. pujian untuk fitur anti-curang), kecocokan itu diabaikan
# untuk tema keluhan dan barisnya ditandai untuk ditinjau manual.
NEGATION_KEYWORDS = ("tidak bisa", "gagal", "tidak dapat", "tak bisa")

# Frasa pujian anti-curang yang mengandung kata negasi. Frasa-frasa ini
# tidak pernah dihitung sebagai keluhan, apa pun temanya.
NEGATION_EXCEPTIONS = (
    "tidak bisa berpindah tab",
    "tidak bisa pindah tab",
    "tidak bisa beralih tab",
    "tidak bisa buka tab lain",
    "tidak bisa membuka tab lain",
    "tidak bisa menyontek",
    "tidak bisa curang",
)


def rating_weight(rating):
    """Bobot berdasarkan rating: 1-2 = 2.0, 3 = 1.5, 4-5 = 1.0.

    Rating kosong/0 (tidak ada rating, mis. testimoni tanpa bintang)
    diberi bobot netral 1.0 — bukan 2.0. Baris tanpa rating tidak boleh
    diperlakukan sebagai keluhan berat.
    """
    if not rating:
        return 1.0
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


def _word_in(text, word):
    """Benar bila kata/frasa muncul di teks.

    Kata pendek (<= 4 huruf, mis. "lag", "bug") dicocokkan sebagai kata
    utuh, supaya tidak salah kena di dalam kata lain ("lag" di "lagi",
    "bug" di "bugil"). Kata yang lebih panjang dicocokkan sebagai
    substring, supaya imbuhan Indonesia tetap kena ("harga" di
    "harganya").
    """
    import re

    if len(word) <= 4:
        return re.search(r"\b" + re.escape(word) + r"\b", text) is not None
    return word in text


def _split_sentences(text):
    """Pecah teks menjadi kalimat (pemisah . ! ?), huruf kecil semua."""
    import re

    return [part.strip() for part in re.split(r"[.!?]+", text.lower()) if part.strip()]


def match_text(review_text):
    """Teks yang dipakai untuk pencocokan tema keluhan.

    Kalimat yang mengandung kata negasi sekaligus kata positif
    (mis. "Siswa tidak bisa berpindah tab saat ujian" — pujian untuk
    fitur anti-curang) dikeluarkan dari pencocokan, karena kata
    negasinya bukan keluhan. Frasa dalam NEGATION_EXCEPTIONS juga
    dikeluarkan. Teks aslinya tetap disimpan untuk kutipan.
    """
    sentences = []
    for sentence in _split_sentences(review_text):
        if any(phrase in sentence for phrase in NEGATION_EXCEPTIONS):
            continue
        if any(_word_in(sentence, word) for word in NEGATION_KEYWORDS) and any(
            _word_in(sentence, word) for word in POSITIVE_WORDS
        ):
            continue
        sentences.append(sentence)
    return " ".join(sentences)


def has_negation_flag(review_text):
    """Benar bila ada kata negasi dalam kalimat yang juga memuji.

    Kecocokan seperti ini tidak dihitung sebagai keluhan, tapi barisnya
    ditandai supaya dibaca manual — tool tidak bisa memastikan sendiri
    apakah itu pujian atau keluhan terselubung.
    """
    lowered = review_text.lower()
    if any(phrase in lowered for phrase in NEGATION_EXCEPTIONS):
        return True
    for sentence in _split_sentences(review_text):
        if any(_word_in(sentence, word) for word in NEGATION_KEYWORDS) and any(
            _word_in(sentence, word) for word in POSITIVE_WORDS
        ):
            return True
    return False


def is_praise(review_text, text_for_match):
    """Benar bila baris ini pujian, bukan keluhan.

    Syaratnya: mengandung kata positif dan tidak mengandung kata
    keluhan apa pun (setelah kalimat negasi-pujian dikeluarkan dari
    pencocokan). Kata kunci tema tidak dipakai di sini, karena tema
    bisa berisi kata topik netral ("soal", "format") yang juga muncul
    di pujian. Baris campuran ("Membantu tapi sering error") tetap
    dihitung keluhan karena mengandung kata keluhan.
    """
    lowered = review_text.lower()
    has_positive = any(_word_in(lowered, word) for word in POSITIVE_WORDS)
    has_complaint = any(_word_in(text_for_match, word) for word in COMPLAINT_WORDS)
    return has_positive and not has_complaint


def analyse(reviews, themes):
    """Kelompokkan review ke tema, hitung bobot dan tandai tema tipis.

    Mengembalikan (ranked, unmatched_low, praise, negation_flagged):
    ranked = tema keluhan terurut, unmatched_low = rating rendah tanpa
    tema, praise = baris pujian (bukan keluhan), negation_flagged =
    baris dengan kecocokan negasi yang perlu ditinjau manual.
    """
    newest = max(
        (review["date"] for review in reviews if review["date"]), default=None
    )
    buckets = {name: [] for name, _ in themes}
    unmatched_low = []
    praise = []
    negation_flagged = []
    for review in reviews:
        weight = rating_weight(review["rating"])
        if (
            newest is not None
            and review["date"] is not None
            and (newest - review["date"]).days <= 180
        ):
            weight *= 1.25
        review = dict(review, weight=weight)
        text_for_match = match_text(review["text"])
        theme_hits = [
            name
            for name, keywords in themes
            if any(_word_in(text_for_match, word) for word in keywords)
        ]
        if has_negation_flag(review["text"]):
            negation_flagged.append(review)
        if is_praise(review["text"], text_for_match):
            praise.append(review)
            continue
        for name in theme_hits:
            buckets[name].append(review)
        matched = bool(theme_hits)
        if not matched and review["rating"] and review["rating"] <= 2:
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
    return ranked, unmatched_low, praise, negation_flagged


def render_markdown(total, dropped, ranked, unmatched_low, praise=None, negation_flagged=None):
    """Susun laporan markdown dari hasil analisis."""
    praise = praise or []
    negation_flagged = negation_flagged or []
    lines = ["# Feedback pengguna", ""]
    lines.append(
        f"Total review dibaca: {total} (dipakai {total - dropped}, "
        f"dibuang {dropped} karena tanpa URL atau tanpa teks)."
    )
    if praise:
        lines.append(
            f"Dari yang dipakai, {len(praise)} baris adalah pujian, "
            "bukan keluhan — tercantum terpisah di bawah, tidak masuk "
            "tema keluhan."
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
    if praise:
        lines.append("## Pujian (bukan keluhan)")
        lines.append("")
        lines.append(
            "Baris-baris ini mengandung kata positif dan tidak cocok "
            "dengan tema keluhan mana pun. Jangan dipakai sebagai bukti "
            "keluhan."
        )
        lines.append("")
        for review in praise[:10]:
            lines.append(
                f"- \"{review['text']}\" — {review['source']}, {review['url']}"
            )
        lines.append("")
    if negation_flagged:
        lines.append("## Cocok negasi — tinjau manual")
        lines.append("")
        lines.append(
            "Baris-baris ini mengandung kata negasi (mis. \"tidak bisa\", "
            "\"gagal\") dalam kalimat yang juga memuji. Tool mengabaikan "
            "kecocokan itu untuk tema keluhan, tapi baca sendiri untuk "
            "memastikan itu memang pujian, bukan keluhan terselubung."
        )
        lines.append("")
        for review in negation_flagged[:10]:
            lines.append(
                f"- \"{review['text']}\" — {review['source']}, {review['url']}"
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
    ranked, unmatched_low, praise, negation_flagged = analyse(reviews, themes)
    report = render_markdown(
        len(reviews) + dropped,
        dropped,
        ranked,
        unmatched_low,
        praise,
        negation_flagged,
    )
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
