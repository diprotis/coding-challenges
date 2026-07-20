"""greet — a friendly CLI greeting, your first argparse tool.

Reader: implement `build_parser` and `greet` so test_greet.py passes.
See README.md for the full spec, examples, and the free exit-code behaviour.
"""
from __future__ import annotations

import argparse


def build_parser() -> argparse.ArgumentParser:
    """Return the argparse parser: positional NAME, -u/--upper, -n/--times."""
    raise NotImplementedError("implement me — see README.md")


def greet(argv: list[str]) -> str:
    """Parse ARGV and return the (possibly upper, possibly repeated) greeting.

    Raises SystemExit (via argparse) on bad usage or -h. See README.md.
    """
    raise NotImplementedError("implement me — see README.md")
