"""srclayout — a pre-build linter for the src/ layout.

Reader: implement `check_src_layout` so test_srclayout.py passes.
See README.md for the exact problem strings and examples.
"""
from __future__ import annotations

def _validate_src()

def check_src_layout(root: str) -> list[str]:
    """Return a SORTED list of layout problems (empty list == OK).

    See README.md for the four exact problem strings this must emit.
    """
    problems: list[str] = []

    # 1. find all src
    # 2. find all pkg
    # 3. find pyproject.toml
    return problems
