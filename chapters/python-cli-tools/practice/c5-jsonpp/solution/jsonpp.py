"""jsonpp — reference solution. Reformat JSON; don't transform it.

The subtle bit is the mutual exclusion of --indent and --compact. A plain
mutually-exclusive group is NOT enough on its own: argparse only counts an
option as "present" for conflict-checking when its parsed value differs from the
action's default (CPython: `if argument_values is not action.default`). So a
group with `--indent` defaulting to 2 would let `--indent 2 --compact` slip
through. The fix used here: give --indent `default=None` inside the group, then
resolve the real default (2) ourselves after parsing.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

DEFAULT_INDENT = 2


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="jsonpp",
        description="Pretty-print or compact JSON from a file or stdin.",
    )
    group = parser.add_mutually_exclusive_group()
    # default=None (not 2) so that even `--indent 2 --compact` is caught by the
    # group — a value equal to the default would otherwise not count as present.
    group.add_argument(
        "--indent", type=int, default=None, metavar="N",
        help=f"pretty-print with N spaces (default {DEFAULT_INDENT})",
    )
    group.add_argument(
        "--compact", action="store_true", help="strip all optional whitespace"
    )
    parser.add_argument(
        "file", nargs="?", help="JSON file to read (default: stdin)"
    )
    return parser


def jsonpp(argv: list[str], stdin, stdout, stderr) -> int:
    args = _build_parser().parse_args(argv)

    # 1. Read the raw text (file or stdin). A read failure is runtime, not usage.
    try:
        raw = Path(args.file).read_text(encoding="utf-8") if args.file else stdin.read()
    except OSError as exc:
        print(f"jsonpp: cannot read input: {exc}", file=stderr)
        return 1

    # 2. Parse it. Malformed input -> stderr + exit 1 (not a traceback).
    try:
        obj = json.loads(raw)
    except json.JSONDecodeError as exc:
        print(f"jsonpp: invalid JSON: {exc}", file=stderr)
        return 1

    # 3. Reformat. json.dumps does the actual work either way.
    if args.compact:
        text = json.dumps(obj, separators=(",", ":"))
    else:
        indent = DEFAULT_INDENT if args.indent is None else args.indent
        text = json.dumps(obj, indent=indent)

    stdout.write(text + "\n")
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(jsonpp(sys.argv[1:], sys.stdin, sys.stdout, sys.stderr))
