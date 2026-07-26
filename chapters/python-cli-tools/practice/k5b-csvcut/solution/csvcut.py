"""csvcut — reference solution. `cut -f`, but it respects CSV quoting."""
from __future__ import annotations

import argparse
import csv


def _field_list(spec: str) -> list[int]:
    """argparse type= converter: '1,3' -> [1, 3]; reject anything else.

    Raising ArgumentTypeError makes argparse emit the standard usage error and
    exit with code 2 — we never call sys.exit ourselves.
    """
    try:
        fields = [int(part) for part in spec.split(",")]
    except ValueError:
        raise argparse.ArgumentTypeError(
            f"expected a comma-separated list of column numbers, got {spec!r}"
        )
    if any(f < 1 for f in fields):
        raise argparse.ArgumentTypeError(
            f"columns are 1-based (>= 1); got {spec!r}"
        )
    return fields


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="csvcut",
        description="Print selected columns of a CSV (comma-aware, 1-based).",
    )
    parser.add_argument(
        "-f", "--fields", type=_field_list, required=True,
        metavar="LIST", help="1-based columns to keep, e.g. 1,3",
    )
    parser.add_argument(
        "file", nargs="?", help="CSV file to read (default: stdin)"
    )
    return parser


def csvcut(argv: list[str], stdin, stdout) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)

    src = open(args.file, newline="", encoding="utf-8") if args.file else stdin
    try:
        reader = csv.reader(src)
        writer = csv.writer(stdout, lineterminator="\n")
        for row in reader:
            try:
                selected = [row[f - 1] for f in args.fields]
            except IndexError:
                # Runtime validation error -> same contract as a usage error.
                parser.error(
                    f"field out of range for a row with {len(row)} column(s)"
                )
            writer.writerow(selected)
    finally:
        if args.file:
            src.close()
    return 0


if __name__ == "__main__":  # pragma: no cover
    import sys

    raise SystemExit(csvcut(sys.argv[1:], sys.stdin, sys.stdout))
