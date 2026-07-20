"""mkpyz — build a single-file zipapp (.pyz) from a package directory.

Reference solution.
"""
from __future__ import annotations

import zipapp


def make_pyz(source_dir: str, main: str, target: str) -> str:
    """Bundle SOURCE_DIR into an executable zipapp at TARGET; return TARGET.

    `zipapp.create_archive` zips everything under SOURCE_DIR and, because we pass
    a `main="module:function"` spec, writes a `__main__.py` into the archive that
    imports the module and calls the function. It returns None and writes the file
    as a side effect, so we return `target` ourselves for chaining.
    """
    zipapp.create_archive(source_dir, target=target, main=main)
    return target
