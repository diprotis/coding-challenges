"""mkpyz — build a single-file zipapp (.pyz) from a package directory.

Reader: implement `make_pyz` so test_mkpyz.py passes. See README.md for the brief.

(The module is named mkpyz.py, NOT zipapp.py, on purpose: a local file called
zipapp.py would shadow the standard-library `zipapp` module you need to call.)
"""
from __future__ import annotations


def make_pyz(source_dir: str, main: str, target: str) -> str:
    """Bundle SOURCE_DIR into an executable zipapp at TARGET; return TARGET.

    MAIN is a "module:function" entry spec (relative to the archive root), e.g.
    "cli:main". See README.md for examples and constraints.
    """
    raise NotImplementedError("implement me — see README.md")
