"""manualflags — parse a small tool's flags by hand, before you're allowed argparse.

Reader: implement `manualflags` so test_manualflags.py passes. See README.md for the
flag set (`-n N`, `-v`), the positionals-are-files rule, and the exit-2 usage errors.
"""
from __future__ import annotations
from typing import Optional


def manualflags(argv: list[str]) -> dict:
    """Parse ARGV (what ``sys.argv[1:]`` would be) by hand.

    Support ``-n N`` (integer value in the NEXT token), ``-v`` (boolean flag,
    default ``False``), and collect all remaining tokens under ``"files"``. Return
    ``{"n": int | None, "verbose": bool, "files": [...]}``.

    A ``-n`` with no following token, or a ``-n`` whose value is not an integer, is
    a usage error: raise ``SystemExit(2)``. See README.md.
    """
    n: Optional[int] = None
    verbose: bool = False
    files: list[str] = []

    i = 0
    while i < len(argv):
        arg = argv[i]
        if arg == "-n":
            i += 1
            if i >= len(argv):
                raise SystemExit(2)
            try:
                n = int(argv[i])
            except ValueError:
                raise SystemExit(2)
        elif arg == "-v":
            verbose = True
        else:
            files.append(arg)
        i += 1

    return {"n": n, "verbose": verbose, "files": files}
