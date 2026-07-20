"""taskcli — a command-line task tracker (Part B project).

Reader: implement `build_parser` and `main` so test_taskcli.py passes. See
README.md for the full spec, the four milestones, and the storage format.

`main(argv)` is the real entry point — Part C points a console script at
`taskcli:main`, so keep that signature intact.
"""
from __future__ import annotations

import argparse


def build_parser() -> argparse.ArgumentParser:
    """Return the fully-wired parser: global --store + add/list/done/rm."""
    raise NotImplementedError("implement me — see README.md")


def main(argv: list[str] | None = None) -> int:
    """Entry point. argv defaults to sys.argv[1:]. Return an exit code:
    0 success, 2 usage error (via argparse), 1 runtime error. See README.md."""
    raise NotImplementedError("implement me — see README.md")


if __name__ == "__main__":
    raise SystemExit(main())
