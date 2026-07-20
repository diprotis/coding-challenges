"""dashm — emit the standard source for a package's __main__.py.

Adding a __main__.py is what makes `python -m yourpkg` runnable. Reader:
implement `dunder_main_source` so test_dashm.py passes. See README.md.
"""
from __future__ import annotations


def dunder_main_source(entry_func: str = "main") -> str:
    """Return the source text for a package's __main__.py that runs `entry_func`.

    See README.md for examples and constraints.
    """
    raise NotImplementedError("implement me — see README.md")
