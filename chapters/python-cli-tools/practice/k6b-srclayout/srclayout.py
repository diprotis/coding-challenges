"""srclayout — a pre-build linter for the src/ layout.

Reader: implement `check_src_layout` so test_srclayout.py passes.
See README.md for the exact problem strings and examples.
"""
from __future__ import annotations


def check_src_layout(root: str) -> list[str]:
    """Return a SORTED list of layout problems (empty list == OK).

    See README.md for the four exact problem strings this must emit.
    """
    raise NotImplementedError("implement me — see README.md")
