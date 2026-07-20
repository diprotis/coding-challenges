"""ftail — last N lines of a text file, in constant memory (like `tail`).

Reader: implement `ftail` so test_ftail.py passes. See README.md for the
scenario, examples, and constraints.
"""
from __future__ import annotations


def ftail(path: str, n: int = 10) -> list[str]:
    """Return the last `n` lines of the text file at `path`, without trailing
    newlines. Hold at most ~`n` lines at once — never the whole file. `n <= 0`
    returns []. See README.md for examples and constraints.
    """
    raise NotImplementedError("implement me — see README.md")
