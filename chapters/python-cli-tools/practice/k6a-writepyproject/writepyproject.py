"""writepyproject — generate a minimal, valid pyproject.toml as a string.

Reader: implement `build_pyproject` so test_writepyproject.py passes.
See README.md for the required tables and examples.
"""
from __future__ import annotations


def build_pyproject(name: str, version: str, description: str, entry: str) -> str:
    """Return a minimal, valid pyproject.toml as a string.

    Must contain a [project] table (name/version/description/requires-python),
    a [build-system] using hatchling, and a [project.scripts] mapping the
    command `name` to `entry`. See README.md.
    """
    raise NotImplementedError("implement me — see README.md")
