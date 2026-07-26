"""notectl — a tiny note manager with add/list/done subcommands.

Reader: implement `notectl` so test_notectl.py passes. See README.md.
This is the git/docker subcommand pattern in miniature.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path
from argparse import ArgumentParser

DONE_PREFIX = "[x] "

def _load(store_path: str) -> list[str]:
    path = Path(store_path)
    if not path.exists():
        return []
    return path.read_text(encoding="utf-8").splitlines()

def _save(store_path: str, notes: list[str]) -> None:
    path = Path(store_path)
    path.write_text("".join(note.strip() + "\n" for note in notes), encoding="utf-8")

def build_parser() -> ArgumentParser:
    # declaring the parser
    parser = ArgumentParser(prog="notectl", description=__doc__)

    # declaring the sub parser
    sub = parser.add_subparsers(dest="cmd", required=True, title="notectl subcommands")

    # adding the add command
    sub_add = sub.add_parser("add", help="add note")
    sub_add.add_argument("note", type=str, help="note to add")

    # adding the list command
    sub_list = sub.add_parser("list", help="list notes")

    # adding the done command
    sub_done = sub.add_parser("done", help="list notes done")
    sub_done.add_argument("n", type=int, help="index of note to mark done")

    return parser


def notectl(argv: list[str], store_path: str) -> int:
    """Parse ARGV, act on the note file at `store_path`, return an exit code.

    add TEXT -> append; list -> print numbered; done N -> prefix "[x] ".
    Return 0 on success, 1 for an out-of-range `done`. Raises SystemExit (via
    argparse) for a missing/unknown subcommand. See README.md.
    """

    args = build_parser().parse_args(argv)
    notes = _load(store_path)

    if args.cmd == "add":
        notes.append(args.note)
        _save(store_path, notes)
        return 0

    if args.cmd == "list":
        for i, note in enumerate(notes):
            print(f"{i + 1}. {note}")
        return 0

    if args.cmd == "done":
        if not(1 <= args.n <= len(notes)):
            print(f"Note {args.n} is out of range.", file=sys.stderr)
            return 1
        line = notes[args.n - 1]
        if not line.startswith(DONE_PREFIX):
            notes[args.n - 1] = DONE_PREFIX + line
            _save(store_path, notes)
        return 0

    return 0  # not reachable
