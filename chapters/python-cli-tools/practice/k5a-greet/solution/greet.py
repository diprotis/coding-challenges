"""greet — reference solution. Declare the interface; argparse does the rest."""
from __future__ import annotations

import argparse
import sys


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="greet",
        description="Print a friendly greeting for NAME.",
    )
    parser.add_argument("name", help="who to greet")
    parser.add_argument(
        "-u", "--upper", action="store_true", help="shout the greeting"
    )
    parser.add_argument(
        "-n", "--times", type=int, default=1, help="repeat the greeting N times"
    )
    return parser


def greet(argv: list[str]) -> str:
    args = build_parser().parse_args(argv)
    line = f"Hello, {args.name}!"
    if args.upper:
        line = line.upper()
    return "\n".join([line] * args.times)


if __name__ == "__main__":  # pragma: no cover
    print(greet(sys.argv[1:]))
