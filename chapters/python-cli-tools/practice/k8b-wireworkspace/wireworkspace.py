"""wireworkspace — emit the root pyproject snippet that wires a workspace member.

Reader: implement `wire_member` so test_wireworkspace.py passes. It returns a
TOML *string*; see README.md for the exact keys the parsed result must contain.
"""
from __future__ import annotations


def wire_member(dist_name: str, existing_members: list[str]) -> str:
    """Return a root-pyproject TOML snippet wiring DIST_NAME as a workspace dep.

    The parsed TOML must expose `[tool.uv.workspace] members` (sorted), a
    `dependencies` list containing DIST_NAME, `[tool.uv.sources]` mapping
    DIST_NAME to `{ workspace = true }`, and `package = false` on the root.
    See README.md.
    """
    raise NotImplementedError("implement me — see README.md")
