"""csvcut — extract selected columns of a CSV, comma-aware (like `cut -f`).

Reader: implement `csvcut` so test_csvcut.py passes. See README.md for the spec.
Use the `csv` module for reading AND writing so quoted commas stay put.
"""
from __future__ import annotations


def csvcut(argv: list[str], stdin, stdout) -> int:
    """Parse ARGV, read CSV from FILE (or `stdin`), write the selected 1-based
    columns to `stdout` as CSV, and return 0.

    Raises SystemExit (via argparse) on bad usage. See README.md.
    """
    raise NotImplementedError("implement me — see README.md")
