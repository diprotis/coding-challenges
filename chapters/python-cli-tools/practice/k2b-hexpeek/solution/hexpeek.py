"""hexpeek — show the first N bytes of a file as hex (reference)."""
from __future__ import annotations


def hexpeek(path: str, n: int = 16) -> str:
    """Return the first N bytes of PATH as lowercase, space-separated hex.

    Two decisions carry the whole tool:
      * BINARY mode ("rb") — we want the bytes exactly as they sit on disk,
        with no newline translation and no decoding. Text mode would turn a
        Windows "\\r\\n" into "\\n" and could crash on non-UTF-8 bytes.
      * f.read(n) reads *at most* n bytes, so n larger than the file just
        returns the whole file, and n == 0 returns b"" -> "".
    """
    with open(path, "rb") as f:
        data = f.read(n)
    return " ".join(f"{b:02x}" for b in data)
