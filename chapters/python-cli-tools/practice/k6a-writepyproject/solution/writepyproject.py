"""writepyproject — generate a minimal, valid pyproject.toml. Reference solution."""
from __future__ import annotations


def build_pyproject(name: str, version: str, description: str, entry: str) -> str:
    """Return a minimal, valid pyproject.toml as a string.

    The three tables every installable tool needs, mirroring the real
    challenges/01-wc/pyproject.toml:
      * [project]        — who the package is (PEP 621 metadata)
      * [project.scripts] — the console command it installs
      * [build-system]   — how to turn the source into a wheel
    """
    return f"""[project]
name = "{name}"
version = "{version}"
description = "{description}"
requires-python = ">=3.12"
dependencies = []

[project.scripts]
{name} = "{entry}"

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"
"""
