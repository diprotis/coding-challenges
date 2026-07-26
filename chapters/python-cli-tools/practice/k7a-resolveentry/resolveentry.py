"""resolveentry — turn a 'module:attr' entry-point spec into the callable it names.

This is exactly what the packaging machinery does when it generates a console
script from `ccwc = "ccwc.cli:main"`: split on ':', import the left, getattr the
right. Reader: implement `resolve_entry` so test_resolveentry.py passes. See
README.md for examples and constraints.
"""
from __future__ import annotations

from typing import Callable


def resolve_entry(spec: str) -> Callable:
    """Resolve an entry-point spec 'module.path:attr.path' to the callable it names.

    See README.md for examples and constraints.
    """
    raise NotImplementedError("implement me — see README.md")
