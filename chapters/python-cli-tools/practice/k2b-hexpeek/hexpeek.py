"""hexpeek — show the first N bytes of a file as hex (magic-number peek).

Reader: implement `hexpeek` so test_hexpeek.py passes. See README.md.
"""
from __future__ import annotations


def hexpeek(path: str, n: int = 16) -> str:
    """Return the first N bytes of the file at PATH as lowercase, space-separated
    hex, e.g. "ca fe ba be". Read in BINARY mode. See README.md for examples.
    """
    with open(path, mode="rb") as f:
        data = f.read(n)
    return " ".join(f"{byte:02x}" for byte in data[:n])
