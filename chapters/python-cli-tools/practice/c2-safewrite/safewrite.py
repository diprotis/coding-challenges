"""safewrite — write a file atomically (temp file + rename).

Reader: implement `safewrite` so test_safewrite.py passes. See README.md.
"""
from __future__ import annotations
import os
import tempfile


def safewrite(path: str, content: str, encoding: str = "utf-8") -> None:
    """Write CONTENT to PATH atomically, using ENCODING. See README.md."""
    dir = os.path.dirname(os.path.abspath(path))
    fd, temp_path = tempfile.mkstemp(dir=dir, prefix=".safewrite-", suffix=".tmp")
    try:
        with os.fdopen(fd, mode="w", encoding=encoding) as f:
            f.write(content)
        os.replace(temp_path, path)
    except Exception as e:
        print(f"Unable to write: {e}")
        os.unlink(temp_path)
        raise

