"""notectl — reference solution. One program, three verbs (the git pattern).

Storage format: a UTF-8 text file, one note per line. A note is "done" when its
line starts with the literal prefix "[x] ". A missing file means "no notes yet".
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

DONE_PREFIX = "[x] "


def _load(store_path: str) -> list[str]:
    path = Path(store_path)
    if not path.exists():
        return []
    return path.read_text(encoding="utf-8").splitlines()


def _save(store_path: str, notes: list[str]) -> None:
    # One note per line, always newline-terminated (empty list -> empty file).
    Path(store_path).write_text(
        "".join(note + "\n" for note in notes), encoding="utf-8"
    )


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="notectl", description="A tiny note manager (add / list / done)."
    )
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_add = sub.add_parser("add", help="append a note")
    p_add.add_argument("text", help="the note text")

    sub.add_parser("list", help="print all notes, numbered")

    p_done = sub.add_parser("done", help="mark note N done")
    p_done.add_argument("n", type=int, help="1-based note number")

    return parser


def notectl(argv: list[str], store_path: str) -> int:
    args = _build_parser().parse_args(argv)
    notes = _load(store_path)

    if args.cmd == "add":
        notes.append(args.text)
        _save(store_path, notes)
        return 0

    if args.cmd == "list":
        for i, note in enumerate(notes, start=1):
            print(f"{i}. {note}")
        return 0

    if args.cmd == "done":
        if not (1 <= args.n <= len(notes)):
            # Runtime error (not misuse of the interface): stderr + exit 1.
            print(f"notectl: no note #{args.n}", file=sys.stderr)
            return 1
        line = notes[args.n - 1]
        if not line.startswith(DONE_PREFIX):
            notes[args.n - 1] = DONE_PREFIX + line
            _save(store_path, notes)
        return 0

    return 0  # unreachable: required=True guarantees a known subcommand


if __name__ == "__main__":  # pragma: no cover
    import os

    default_store = os.environ.get("NOTECTL_STORE", "notes.txt")
    raise SystemExit(notectl(sys.argv[1:], default_store))
