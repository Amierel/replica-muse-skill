#!/usr/bin/env python3
"""Hitung skor parity clone dari matriks fitur (features.csv).

Skor dihitung per baris yang tidak di-skip. Bobot prioritas:
must = 3, should = 2, could = 1. Status clone: yes = 1.0,
partial = 0.5, no = 0.0. Baris dengan clone = skip tidak dinilai
(fitur yang sengaja tidak di-clone) dan tidak menambah skor.

Keluar dengan kode 1 bila ada must-have yang masih "no", 0 bila semua
must-have sudah yes atau partial. Hanya memakai Python standard library
dan tidak menyentuh network.

Contoh:
    python3 parity.py replica/features.csv
    python3 parity.py replica/features.csv --json
"""

import argparse
import csv
import json
import sys
from pathlib import Path

WEIGHTS = {"must": 3.0, "should": 2.0, "could": 1.0}
VALUES = {"yes": 1.0, "partial": 0.5, "no": 0.0}


def load_rows(path):
    """Baca features.csv, kembalikan daftar baris yang bersih."""
    try:
        handle = Path(path).open(newline="", encoding="utf-8")
    except OSError as exc:
        print(f"parity: tidak bisa membuka {path}: {exc}", file=sys.stderr)
        sys.exit(2)
    with handle:
        reader = csv.DictReader(handle)
        required = {"feature", "priority", "clone"}
        if reader.fieldnames is None or not required.issubset(
            {name.strip() for name in reader.fieldnames}
        ):
            print(
                "parity: features.csv harus punya kolom feature, priority, "
                "dan clone",
                file=sys.stderr,
            )
            sys.exit(2)
        rows = []
        for number, raw in enumerate(reader, start=2):
            feature = (raw.get("feature") or "").strip()
            priority = (raw.get("priority") or "").strip().lower()
            clone = (raw.get("clone") or "").strip().lower()
            if not feature:
                continue
            if priority not in WEIGHTS:
                print(
                    f"parity: baris {number} ({feature}): prioritas "
                    f"'{priority}' tidak dikenal, dihitung sebagai could",
                    file=sys.stderr,
                )
                priority = "could"
            if clone == "skip":
                continue
            if clone not in VALUES:
                print(
                    f"parity: baris {number} ({feature}): status clone "
                    f"'{clone}' tidak dikenal (pakai yes/partial/no/skip)",
                    file=sys.stderr,
                )
                sys.exit(2)
            rows.append(
                {
                    "feature": feature,
                    "area": (raw.get("area") or "").strip(),
                    "priority": priority,
                    "clone": clone,
                }
            )
    return rows


def score(rows):
    """Hitung skor total, skor per area, dan must-have yang hilang."""
    earned = 0.0
    possible = 0.0
    by_area = {}
    missing_must = []
    for row in rows:
        weight = WEIGHTS[row["priority"]]
        earned += weight * VALUES[row["clone"]]
        possible += weight
        area = row["area"] or "(tanpa area)"
        got, total = by_area.get(area, (0.0, 0.0))
        by_area[area] = (got + weight * VALUES[row["clone"]], total + weight)
        if row["priority"] == "must" and row["clone"] == "no":
            missing_must.append(row["feature"])
    total_score = (earned / possible * 100.0) if possible else 0.0
    area_scores = {
        area: (got / total * 100.0 if total else 0.0)
        for area, (got, total) in sorted(by_area.items())
    }
    return {
        "score": round(total_score, 1),
        "features_counted": len(rows),
        "missing_must": missing_must,
        "area_scores": area_scores,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Hitung skor parity clone dari features.csv."
    )
    parser.add_argument("csv_path", help="path ke features.csv")
    parser.add_argument(
        "--json", action="store_true", help="tampilkan hasil sebagai JSON"
    )
    args = parser.parse_args(argv)

    rows = load_rows(args.csv_path)
    if not rows:
        print("parity: tidak ada fitur yang bisa dinilai", file=sys.stderr)
        return 2
    result = score(rows)

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"Skor parity: {result['score']}% "
              f"({result['features_counted']} fitur dinilai)")
        for area, value in result["area_scores"].items():
            print(f"  {area}: {value:.1f}%")
        if result["missing_must"]:
            print("Must-have yang masih hilang:")
            for name in result["missing_must"]:
                print(f"  - {name}")
            print("Belum bisa rilis: ada must-have yang belum selesai.")
        else:
            print("Semua must-have sudah yes atau partial.")
    return 1 if result["missing_must"] else 0


if __name__ == "__main__":
    sys.exit(main())
