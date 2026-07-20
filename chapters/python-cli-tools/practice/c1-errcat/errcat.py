"""errcat — a cat that reports missing files on stderr with a real exit code.

Reader: implement `errcat` so test_errcat.py passes. See README.md for the brief.
"""
from __future__ import annotations


def errcat(paths: list[str], stdout, stderr) -> int:
    """Concatenate readable files in PATHS to STDOUT; report failures on STDERR.

    Returns 0 if every path was read successfully, 1 if any path failed.
    See README.md for the scenario and constraints.
    """
    raise NotImplementedError("implement me — see README.md")
