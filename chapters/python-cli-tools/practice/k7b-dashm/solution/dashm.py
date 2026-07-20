"""dashm — emit the standard source for a package's __main__.py. Reference solution."""
from __future__ import annotations


def dunder_main_source(entry_func: str = "main") -> str:
    """Return the source text for a package's __main__.py that runs `entry_func`.

    The standard two-statement body: a relative import of the entry function from
    the sibling `cli` module, then `raise SystemExit(...)` so the function's return
    value becomes the process exit code (same mechanism as `sys.exit`).
    """
    return f"from .cli import {entry_func}\n\nraise SystemExit({entry_func}())\n"
