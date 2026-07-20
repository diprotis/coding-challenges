"""chunkcopy — copy a file in fixed-size binary chunks, return bytes copied.

Reader: implement `chunkcopy` so test_chunkcopy.py passes. See README.md for
the scenario, the required entry point, and constraints.
"""
from __future__ import annotations


def chunkcopy(src: str, dst: str, chunk_size: int = 65536) -> int:
    """Copy the file at `src` to `dst` in binary chunks of `chunk_size` bytes.
    Return the total number of bytes copied. Never hold more than one chunk in
    memory. See README.md for constraints.
    """
    raise NotImplementedError("implement me — see README.md")
