"""ismember — decide whether a path would be discovered as a uv workspace member.

Reader: implement `is_member` so test_ismember.py passes. See README.md for the
precise segment-by-segment matching rule and examples.
"""
from __future__ import annotations


def is_member(member_globs: list[str], candidate_relpath: str) -> bool:
    """Return True iff CANDIDATE_RELPATH matches any glob in MEMBER_GLOBS.

    Match segment-by-segment: `*` matches exactly one path segment and never
    crosses a `/`. See README.md for examples and constraints.
    """
    raise NotImplementedError("implement me — see README.md")
