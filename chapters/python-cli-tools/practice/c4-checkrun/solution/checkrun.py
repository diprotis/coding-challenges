"""Reference implementation of checkrun.checkrun. Passes test_checkrun.py."""
from __future__ import annotations

from typing import TextIO

USAGE = "usage: checkrun [-q] NAME"


def checkrun(argv: list[str], stdout: TextIO, stderr: TextIO) -> int:
    quiet = False
    names: list[str] = []

    # --- parse (by hand, phase-4 style) ---
    for tok in argv:
        if tok == "-q":
            quiet = True
        elif tok.startswith("-") and tok != "-":
            # Unknown option -> usage error.
            print(USAGE, file=stderr)
            return 2
        else:
            names.append(tok)

    # Exactly one NAME is required.
    if len(names) != 1:
        print(USAGE, file=stderr)
        return 2

    name = names[0]

    # --- the "check": passes iff NAME has even length ---
    if len(name) % 2 == 0:
        if not quiet:
            print(f"PASS: {name}", file=stdout)
        return 0

    # Failure is always reported, even under -q.
    print(f"FAIL: {name}", file=stderr)
    return 1
