"""peek — inspect any file: size, a text/binary guess, and a head or hex preview.

Reference solution for the chapter capstone. Uses every Part of the chapter:
  Part A  streams, a capped (lazy) read, stdin, exit codes
  Part B  argparse: positional FILE, -n/--lines, --hex, usage exit 2
  Part C  a `main(argv)` entry point shaped for a console script
  Part D  ships as a console script, `python -m peek`, or a peek.pyz

Run:  python peek.py FILE   |   python peek.py -n 3 FILE   |   cat f | python peek.py
"""
from __future__ import annotations

import argparse
import codecs
import os
import sys
from pathlib import Path

# How many bytes we ever read to form the preview + kind guess. Reading only
# this much is what lets peek inspect a 10 GB file without slurping it (Part A).
SAMPLE_CAP = 8192
HEX_COLS = 16  # bytes per row of hex output


def looks_binary(sample: bytes) -> bool:
    """Guess whether SAMPLE is binary: a NUL byte, or bytes that aren't UTF-8.

    Uses an *incremental* UTF-8 decoder with final=False so that a text file
    whose sample boundary splits a multi-byte character (e.g. a chopped 'é')
    is not misread as binary — the partial trailing bytes are simply buffered.
    """
    if b"\x00" in sample:
        return True
    decoder = codecs.getincrementaldecoder("utf-8")()
    try:
        decoder.decode(sample, final=False)
        return False
    except UnicodeDecodeError:
        return True


def hex_preview(data: bytes, cols: int = HEX_COLS) -> str:
    """Render DATA as offset / hex / ASCII rows, in the style of `xxd`/`hexdump`."""
    rows = []
    for offset in range(0, len(data), cols):
        chunk = data[offset:offset + cols]
        hex_part = " ".join(f"{b:02x}" for b in chunk)
        ascii_part = "".join(chr(b) if 32 <= b < 127 else "." for b in chunk)
        rows.append(f"{offset:08x}  {hex_part:<{cols * 3}} {ascii_part}")
    return "\n".join(rows)


def _read_sample(path_or_stream) -> tuple[str, int, bytes]:
    """Return (name, size, sample) for a path or an already-open stream.

    For a path we stat the true size (cheap) but read only SAMPLE_CAP bytes for
    the preview — so `size` is honest while the read stays lazy. For a stream we
    read one capped chunk; a str chunk (e.g. from a StringIO) is encoded to bytes.
    """
    if isinstance(path_or_stream, (str, os.PathLike)):
        path = Path(path_or_stream)
        size = path.stat().st_size          # true size, no full read
        with path.open("rb") as handle:
            sample = handle.read(SAMPLE_CAP)  # capped: never slurps a huge file
        return path.name, size, sample

    # Otherwise treat it as an open stream (stdin's binary buffer, BytesIO, ...).
    stream = path_or_stream
    chunk = stream.read(SAMPLE_CAP)
    if isinstance(chunk, str):
        chunk = chunk.encode("utf-8")
    return "<stdin>", len(chunk), chunk


def inspect(path_or_stream, lines: int = 5, force_hex: bool = False) -> str:
    """Return a short report for a file path or an open stream.

    Report is one header line — "<name>: <size> bytes, <kind>" — followed by
    either the first LINES text lines, or LINES rows of hex (when the content
    looks binary, or FORCE_HEX is set).
    """
    name, size, sample = _read_sample(path_or_stream)
    binary = looks_binary(sample)
    kind = "binary" if binary else "text"
    header = f"{name}: {size} bytes, {kind}"

    if force_hex or binary:
        body = hex_preview(sample[:lines * HEX_COLS])
    else:
        text = sample.decode("utf-8", errors="replace")
        body = "\n".join(text.splitlines()[:lines])

    return f"{header}\n{body}" if body else header


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="peek",
        description="Inspect a file: size, a text/binary guess, and a preview.",
    )
    parser.add_argument("file", nargs="?",
                        help="file to inspect; omit to read stdin")
    parser.add_argument("-n", "--lines", type=int, default=5,
                        help="head lines (text) or rows of 16 bytes (hex); default 5")
    parser.add_argument("--hex", action="store_true", dest="force_hex",
                        help="force a hex preview even for text")
    return parser


def main(argv: list[str] | None = None) -> int:
    """Entry point. Returns a process exit code (0 ok, 1 file error, 2 usage)."""
    args = build_parser().parse_args(argv)  # SystemExit(2) on bad usage, 0 on -h

    if args.file is None:
        report = inspect(sys.stdin.buffer, args.lines, args.force_hex)
    else:
        try:
            report = inspect(args.file, args.lines, args.force_hex)
        except OSError as exc:
            reason = exc.strerror or exc.__class__.__name__
            print(f"peek: {args.file}: {reason}", file=sys.stderr)
            return 1

    print(report)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
