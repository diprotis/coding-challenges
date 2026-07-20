"""shebang — make a .py script directly runnable with a shebang + x-bit.

Reference solution.
"""
from __future__ import annotations

import os
import stat


def make_executable(path: str, interpreter: str = "/usr/bin/env python3") -> None:
    """Prepend a `#!<interpreter>` shebang to PATH and set its executable bit.

    Idempotent: only prepend the shebang if the file doesn't already start with
    `#!`, so running this repeatedly (e.g. on every CI build) never stacks lines.
    """
    with open(path, "r", encoding="utf-8") as f:
        content = f.read()

    if not content.startswith("#!"):
        content = f"#!{interpreter}\n" + content
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)

    # OR the owner-execute bit into the existing mode, preserving read/write.
    mode = os.stat(path).st_mode
    os.chmod(path, mode | stat.S_IXUSR)
