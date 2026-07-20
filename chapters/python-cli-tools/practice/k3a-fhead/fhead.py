"""fhead — first N lines of a text file, read lazily (like `head`).

Reader: implement `fhead` so test_fhead.py passes. See README.md for the
scenario, examples, and constraints.
"""
from __future__ import annotations


def fhead(path: str, n: int = 10) -> list[str]:
    """Return the first `n` lines of the text file at `path`, without trailing
    newlines. Read lazily: stop after `n` lines — do not slurp the whole file.
    `n <= 0` returns []. See README.md for examples and constraints.
    """
    raise NotImplementedError("implement me — see README.md")
