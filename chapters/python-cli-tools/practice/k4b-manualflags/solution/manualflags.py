"""Reference implementation of manualflags.manualflags. Passes test_manualflags.py."""
from __future__ import annotations

import sys


def manualflags(argv: list[str]) -> dict:
    n: int | None = None
    verbose = False
    files: list[str] = []

    i = 0
    while i < len(argv):
        tok = argv[i]
        if tok == "-n":
            # The value lives in the NEXT token. Advance the cursor by 2.
            if i + 1 >= len(argv):
                print("manualflags: option '-n' requires a value", file=sys.stderr)
                raise SystemExit(2)
            raw = argv[i + 1]
            try:
                n = int(raw)
            except ValueError:
                print(
                    f"manualflags: '-n' expects an integer, got {raw!r}",
                    file=sys.stderr,
                )
                raise SystemExit(2)
            i += 2
        elif tok == "-v":
            verbose = True
            i += 1
        else:
            files.append(tok)
            i += 1

    return {"n": n, "verbose": verbose, "files": files}
