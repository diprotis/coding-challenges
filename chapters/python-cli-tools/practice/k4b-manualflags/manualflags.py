"""manualflags — parse a small tool's flags by hand, before you're allowed argparse.

Reader: implement `manualflags` so test_manualflags.py passes. See README.md for the
flag set (`-n N`, `-v`), the positionals-are-files rule, and the exit-2 usage errors.
"""
from __future__ import annotations


def manualflags(argv: list[str]) -> dict:
    """Parse ARGV (what ``sys.argv[1:]`` would be) by hand.

    Support ``-n N`` (integer value in the NEXT token), ``-v`` (boolean flag,
    default ``False``), and collect all remaining tokens under ``"files"``. Return
    ``{"n": int | None, "verbose": bool, "files": [...]}``.

    A ``-n`` with no following token, or a ``-n`` whose value is not an integer, is
    a usage error: raise ``SystemExit(2)``. See README.md.
    """
    raise NotImplementedError("implement me — see README.md")
