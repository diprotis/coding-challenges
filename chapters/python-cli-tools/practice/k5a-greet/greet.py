"""greet — a friendly CLI greeting, your first argparse tool.

Reader: implement `build_parser` and `greet` so test_greet.py passes.
See README.md for the full spec, examples, and the free exit-code behaviour.
"""
from __future__ import annotations

import argparse


def build_parser() -> argparse.ArgumentParser:
    """Return the argparse parser: positional NAME, -u/--upper, -n/--times."""
    parser = argparse.ArgumentParser()
    parser.add_argument("name", type=str)
    parser.add_argument("-u", "--upper", action="store_true", help="uppercase the name")
    parser.add_argument("-n", "--times", type=int, default=1, help="number of times to greet.")
    return parser


def greet(argv: list[str]) -> str:
    """Parse ARGV and return the (possibly upper, possibly repeated) greeting.

    Raises SystemExit (via argparse) on bad usage or -h. See README.md.
    """
    parser = build_parser()
    args = parser.parse_args(argv)
    name: str = args.name
    upper: bool = args.upper
    times: int = args.times
    response = "\n".join([f"Hello, {name}!" for _ in range(times)])
    return response.upper() if upper else response

