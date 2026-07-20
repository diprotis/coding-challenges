"""ismember — decide whether a path is a uv workspace member. Reference solution."""
from __future__ import annotations

import fnmatch
from pathlib import PurePosixPath


def is_member(member_globs: list[str], candidate_relpath: str) -> bool:
    """Return True iff CANDIDATE_RELPATH matches any glob in MEMBER_GLOBS.

    The rule uv (and shells, and PurePath.match) use: a single `*` matches one
    path *segment* and never crosses a `/`. We reproduce that by comparing
    segment-by-segment, which is stricter than a naive whole-string fnmatch.
    """
    # PurePosixPath.parts splits on "/" and drops a trailing slash for us, so
    # "challenges/01-wc/" and "challenges/01-wc" yield the same tuple.
    cand_parts = PurePosixPath(candidate_relpath).parts
    for glob in member_globs:
        glob_parts = PurePosixPath(glob).parts
        # A `*` is one segment, so a match requires the SAME segment count...
        if len(glob_parts) != len(cand_parts):
            continue
        # ...and each segment matching its glob under shell wildcard rules.
        # fnmatchcase (not fnmatch) so matching is case-sensitive and stable
        # regardless of the host OS.
        if all(fnmatch.fnmatchcase(seg, pat)
               for seg, pat in zip(cand_parts, glob_parts)):
            return True
    return False
