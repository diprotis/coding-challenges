"""errcat — a cat that reports missing files on stderr with a real exit code.

Reference solution.
"""
from __future__ import annotations


def errcat(paths: list[str], stdout, stderr) -> int:
    """Concatenate readable files in PATHS to STDOUT; report failures on STDERR.

    Returns 0 if every path was read successfully, 1 if any path failed.
    """
    exit_code = 0
    for path in paths:
        try:
            with open(path, "r", encoding="utf-8") as f:
                stdout.write(f.read())
        except OSError as exc:
            # One OSError subclass covers not-found, permission-denied, and
            # is-a-directory. strerror is the human phrase ("No such file...").
            reason = exc.strerror or exc.__class__.__name__
            print(f"errcat: {path}: {reason}", file=stderr)
            exit_code = 1
    return exit_code
