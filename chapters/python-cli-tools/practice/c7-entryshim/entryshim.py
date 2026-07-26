"""entryshim — reproduce, in pure Python, what pip/hatch generate for a console
script: resolve an entry-point spec and RUN it, capturing the exit code the
terminal would see.

Reader: implement `run_entry` so test_entryshim.py passes. See README.md for the
situation, the required signature, and the one hint.
"""
from __future__ import annotations


def run_entry(spec: str, argv: list[str], stdout, stderr) -> int:
    """Resolve `spec` (module:attr) and call it as callable(argv, stdout, stderr),
    returning the exit code the terminal would see.

    See README.md for the full behaviour and constraints.
    """
    raise NotImplementedError("implement me — see README.md")
