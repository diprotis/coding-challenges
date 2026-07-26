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
    return f"""
    [project]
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

    [tool.hatch.build.targets.wheel]
    packages = ["src/{name}"]
    """
