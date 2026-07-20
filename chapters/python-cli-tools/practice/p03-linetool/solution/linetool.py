"""linetool — reference solution. Part A in one tool: streams + encoding + scale."""
from __future__ import annotations

from collections import deque
from typing import TextIO


def linetool(path: str, *, mode: str, n: int, out: TextIO, err: TextIO,
             encoding: str = "utf-8") -> int:
    # Phase 1: validate up front; a bad mode is a usage error -> stderr + exit 2.
    if mode not in ("head", "tail"):
        err.write(f"linetool: unknown mode: {mode!r} (expected 'head' or 'tail')\n")
        return 2

    # Phase 1 + 2: open with the caller's encoding; a missing file -> stderr + exit 2.
    try:
        f = open(path, "r", encoding=encoding)
    except FileNotFoundError:
        err.write(f"linetool: {path}: No such file or directory\n")
        return 2

    # Phase 3: read lazily (head) or in constant memory (tail); write verbatim.
    with f:
        if n <= 0:
            return 0
        if mode == "head":
            for i, line in enumerate(f):
                if i >= n:
                    break                     # stop early: never slurp the file
                out.write(line)
        else:  # tail
            for line in deque(f, maxlen=n):   # keep only the last n lines
                out.write(line)
    return 0
