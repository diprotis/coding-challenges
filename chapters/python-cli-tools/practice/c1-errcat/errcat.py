"""errcat — a cat that reports missing files on stderr with a real exit code.

Reader: implement `errcat` so test_errcat.py passes. See README.md for the brief.
"""
from __future__ import annotations


def errcat(paths: list[str], stdout, stderr) -> int:
    """Concatenate readable files in PATHS to STDOUT; report failures on STDERR.

    Returns 0 if every path was read successfully, 1 if any path failed.
    See README.md for the scenario and constraints.
    """
    exit_code = 0
    for path in paths:
        try:
            with open(file=path, mode="r", encoding="utf-8") as f:
                stdout.write(f.read())
        except Exception as e:
            reason = e.__class__.__name__ 
            print(f"errcat: {path}: {reason}", file=stderr)
            exit_code = 1
    return exit_code
