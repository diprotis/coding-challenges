"""linetool — peek at the head or tail of a (possibly huge) text file.

Reader: implement `linetool` so test_linetool.py passes. See README.md for the
scenario, the required entry point, milestones, and acceptance.

This is the Part A project: it reads lazily / in constant memory (Phase 3),
honours the caller's encoding (Phase 2), and follows the out/err/exit-code
stream contract (Phase 1) — with the streams injected so it stays testable.
"""
from __future__ import annotations

from typing import TextIO


def linetool(path: str, *, mode: str, n: int, out: TextIO, err: TextIO,
             encoding: str = "utf-8") -> int:
    """Write the first/last `n` lines of `path` to `out`; return an exit code.

    mode="head" writes the first n lines (lazily); mode="tail" writes the last
    n lines (constant memory). Lines are written verbatim (with their newline
    terminators). Returns 0 on success, 2 if the file does not exist. See
    README.md for milestones and constraints.
    """
    raise NotImplementedError("implement me — see README.md")
