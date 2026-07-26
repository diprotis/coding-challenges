"""shout — uppercase a stream. Reference solution."""
from __future__ import annotations


def shout(text: str) -> str:
    """Return TEXT uppercased.

    `str.upper()` returns a new string with every cased character mapped to
    upper case using the Unicode database, so "café" -> "CAFÉ" and newlines,
    digits, and punctuation pass through untouched.
    """
    return text.upper()
