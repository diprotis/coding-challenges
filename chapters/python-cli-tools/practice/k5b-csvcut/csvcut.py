"""csvcut — extract selected columns of a CSV, comma-aware (like `cut -f`).

Reader: implement `csvcut` so test_csvcut.py passes. See README.md for the spec.
Use the `csv` module for reading AND writing so quoted commas stay put.
"""
from __future__ import annotations
from argparse import ArgumentParser
import argparse
import csv


def field_list(spec: str) -> list[int]:
    fields = []
    try:
        fields = [int(part) for part in spec.split(",")]
    except ValueError:
        raise argparse.ArgumentTypeError(f"Invalid field list: {spec}")
    if len(fields) == 0:
        raise argparse.ArgumentTypeError(f"Field list cannot be empty: {spec}")
    if any(f < 1 for f in fields):
        raise argparse.ArgumentTypeError(f"Field numbers must be positive: {spec}")
    return fields


def csvcut(argv: list[str], stdin, stdout) -> int:
    """Parse ARGV, read CSV from FILE (or `stdin`), write the selected 1-based
    columns to `stdout` as CSV, and return 0.

    Raises SystemExit (via argparse) on bad usage. See README.md.
    """
    parser = ArgumentParser(
        prog="csvcut",
        description="Extract selected columns of a CSV, comma-aware (like `cut -f`)."
    )
    parser.add_argument(
        "-f",
        "--fields",
        required=True,
        type=field_list,
        help="Comma-separated list of 1-based column numbers to extract"
    )
    parser.add_argument(
        "file",
        nargs="?",
        default=stdin,
        help="CSV file to read (default: stdin)"
    )

    args = parser.parse_args(argv)

    with open(args.file, newline="") if args.file is not stdin else stdin as f:
        reader = csv.reader(f)
        writer = csv.writer(stdout, lineterminator="\n")
        for row in reader:
            try:
                writer.writerow([row[i - 1] for i in args.fields])
            except IndexError:
                parser.error(f"Field number out of range in row: {row}")
    return 0
