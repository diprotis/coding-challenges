"""resolveentry — turn a 'module:attr' entry-point spec into a callable. Reference solution."""
from __future__ import annotations

import importlib
from typing import Callable


def resolve_entry(spec: str) -> Callable:
    """Resolve an entry-point spec 'module.path:attr.path' to the callable it names.

    This is the split-import-getattr the packaging machinery performs for every
    console script: partition on the first ':', import the left as a module, then
    walk the right as a chain of getattr lookups.
    """
    if ":" not in spec:
        raise ValueError(f"entry-point spec has no ':': {spec!r}")
    module_path, _, attr_path = spec.partition(":")
    obj = importlib.import_module(module_path)          # left of ':' — one import
    for name in attr_path.split("."):                   # right of ':' — dotted attrs
        obj = getattr(obj, name)
    return obj
