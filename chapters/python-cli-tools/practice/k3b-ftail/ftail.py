"""ftail — last N lines of a text file, in constant memory (like `tail`).

Reader: implement `ftail` so test_ftail.py passes. See README.md for the
scenario, examples, and constraints.
"""
from __future__ import annotations
from collections import deque


def ftail(path: str, n: int = 10) -> list[str]:
    """Return the last `n` lines of the text file at `path`, without trailing
    newlines. Hold at most ~`n` lines at once — never the whole file. `n <= 0`
    returns []. See README.md for examples and constraints.
    """
    if n <= 0:
        return []
    with open(path, mode="r", encoding="utf-8") as f:
        tail = deque(f, maxlen=n)
        lines = [line.rstrip("\n") for line in tail]
    return lines
