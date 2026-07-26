"""teeish — copy text to a file object AND return it, like tee(1). Reference solution."""
from __future__ import annotations


def teeish(text: str, out) -> str:
    """Write TEXT to the writable text file object OUT and return TEXT unchanged.

    Two effects in one call: the side effect (writing to OUT) captures a copy,
    and the return value lets the caller forward the same text onward (e.g. to
    sys.stdout). Using out.write (not print) means no trailing newline is added.
    """
    out.write(text)
    return text
