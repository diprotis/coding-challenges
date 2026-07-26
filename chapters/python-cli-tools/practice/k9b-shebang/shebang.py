"""shebang — make a .py script directly runnable (./tool) with a shebang + x-bit.

Reader: implement `make_executable` so test_shebang.py passes. See README.md.
"""
from __future__ import annotations


def make_executable(path: str, interpreter: str = "/usr/bin/env python3") -> None:
    """Prepend a `#!<interpreter>` shebang to the file at PATH and mark it +x.

    Idempotent: calling twice must not add a second shebang. See README.md.
    """
    raise NotImplementedError("implement me — see README.md")
