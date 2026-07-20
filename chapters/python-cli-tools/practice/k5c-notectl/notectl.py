"""notectl — a tiny note manager with add/list/done subcommands.

Reader: implement `notectl` so test_notectl.py passes. See README.md.
This is the git/docker subcommand pattern in miniature.
"""
from __future__ import annotations


def notectl(argv: list[str], store_path: str) -> int:
    """Parse ARGV, act on the note file at `store_path`, return an exit code.

    add TEXT -> append; list -> print numbered; done N -> prefix "[x] ".
    Return 0 on success, 1 for an out-of-range `done`. Raises SystemExit (via
    argparse) for a missing/unknown subcommand. See README.md.
    """
    raise NotImplementedError("implement me — see README.md")
