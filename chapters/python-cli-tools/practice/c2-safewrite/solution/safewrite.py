"""safewrite — write a file atomically (temp file + rename) (reference)."""
from __future__ import annotations

import os
import tempfile


def safewrite(path: str, content: str, encoding: str = "utf-8") -> None:
    """Write CONTENT to PATH atomically, encoded with ENCODING.

    Strategy: write to a temp file in the SAME directory as the target, then
    atomically rename it over the target with os.replace(). A reader of PATH
    sees either the whole old file or the whole new file, never a partial one.
    If encoding/writing fails, the temp file is cleaned up and PATH is left
    untouched.
    """
    directory = os.path.dirname(os.path.abspath(path)) or "."
    # Temp file in the same dir -> same filesystem -> the rename is atomic.
    fd, tmp = tempfile.mkstemp(dir=directory, prefix=".safewrite-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding=encoding, newline="") as f:
            f.write(content)
        os.replace(tmp, path)  # atomic swap; overwrites an existing PATH
    except BaseException:
        # Encoding failed, disk full, whatever — don't leave a half-written temp.
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise
