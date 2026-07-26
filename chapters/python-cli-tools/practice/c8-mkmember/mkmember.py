"""mkmember — scaffold a uv workspace member and wire it into the root pyproject.

Reader: implement `mkmember` so test_mkmember.py passes. See README.md for the
full contract (member tree + hatchling pyproject + src layout stub + root patch).
"""
from __future__ import annotations


def mkmember(root: str, slug: str, dist_name: str, command: str) -> dict:
    """Scaffold a new workspace member under ROOT and wire it into the root pyproject.

    Under `root/challenges/<slug>/` create a hatchling `pyproject.toml` (console
    script `command = "<dist_name>.cli:main"`, wheel packages `src/<dist_name>`),
    a `src/<dist_name>/` package with an `__init__.py` and a `cli.py` whose
    `main() -> None` raises NotImplementedError, and a `tests/` dir. Then patch
    `root/pyproject.toml` to depend on `dist_name` and source it from the
    workspace. Return a dict of created/modified paths. See README.md.
    """
    raise NotImplementedError("implement me — see README.md")
