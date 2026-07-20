"""peek — inspect any file: size, a text/binary guess, and a head or hex preview.

Chapter CAPSTONE. Reader: implement `inspect` and `main` so test_peek.py passes.
See README.md for the full spec, the four milestones, and the acceptance list.

This is the whole chapter in one tool:
  Part A  read files/stdin safely and at scale (no slurping a huge file)
  Part B  parse a real CLI: FILE positional, -n/--lines, --hex, exit codes
  Part C  a main(argv) entry point shaped for a console script
  Part D  designed to ship as a console script, `python -m peek`, or a .pyz
"""
from __future__ import annotations

import sys


def inspect(path_or_stream, lines: int = 5, force_hex: bool = False) -> str:
    """Return a short report for a file path OR an open stream.

    Header line "<name>: <size> bytes, <kind>" (kind is "text" or "binary"),
    then either the first LINES text lines or LINES rows of a hex preview.
    See README.md for exact formatting and examples.
    """
    raise NotImplementedError("implement me — see README.md")


def main(argv: list[str] | None = None) -> int:
    """Entry point. Parse argv, print the report, return an exit code.

    0 = ok, 1 = file error (missing/unreadable), 2 = bad usage (argparse).
    argv defaults to sys.argv[1:]. See README.md for the CLI contract.
    """
    raise NotImplementedError("implement me — see README.md")


if __name__ == "__main__":
    raise SystemExit(main())
