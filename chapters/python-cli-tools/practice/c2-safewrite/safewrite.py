"""safewrite — write a file atomically (temp file + rename).

Reader: implement `safewrite` so test_safewrite.py passes. See README.md.
"""
from __future__ import annotations


def safewrite(path: str, content: str, encoding: str = "utf-8") -> None:
    """Write CONTENT to PATH atomically, using ENCODING. See README.md."""
    raise NotImplementedError("implement me — see README.md")
