"""Judge for k8a-ismember. Run: python3 -m pytest k8a-ismember

Pure string reasoning about paths — no filesystem, fully deterministic and offline.
"""
from __future__ import annotations

from ismember import is_member


def test_glob_matches_one_segment():
    assert is_member(["challenges/*"], "challenges/01-wc") is True


def test_glob_does_not_cross_slash():
    # `*` is one segment: a deeper path must NOT match.
    assert is_member(["challenges/*"], "challenges/01-wc/src/ccwc") is False


def test_different_top_dir_is_not_a_member():
    assert is_member(["challenges/*"], "other/x") is False


def test_too_shallow_is_not_a_member():
    # "challenges" has one segment; "challenges/*" needs two.
    assert is_member(["challenges/*"], "challenges") is False


def test_multiple_globs_second_one_matches():
    assert is_member(["pkgs/*", "challenges/*"], "pkgs/taskcli") is True


def test_exact_match_glob_no_wildcard():
    assert is_member(["challenges/01-wc"], "challenges/01-wc") is True


def test_exact_match_glob_rejects_other():
    assert is_member(["challenges/01-wc"], "challenges/02-foo") is False


def test_empty_globs_is_false():
    assert is_member([], "challenges/01-wc") is False


def test_returns_bool():
    assert isinstance(is_member(["challenges/*"], "challenges/01-wc"), bool)


# --- edge cases the README implies but does not tabulate --------------------

def test_trailing_slash_on_candidate_is_insignificant():
    assert is_member(["challenges/*"], "challenges/01-wc/") is True


def test_question_mark_matches_single_char():
    # fnmatch semantics: ? is exactly one character within a segment.
    assert is_member(["challenges/0?-wc"], "challenges/01-wc") is True
    assert is_member(["challenges/0?-wc"], "challenges/012-wc") is False


def test_char_class_within_a_segment():
    assert is_member(["v[0-9]/*"], "v2/app") is True
    assert is_member(["v[0-9]/*"], "vx/app") is False


def test_two_level_glob_matches_two_segments_only():
    assert is_member(["a/*/c"], "a/b/c") is True
    assert is_member(["a/*/c"], "a/c") is False
    assert is_member(["a/*/c"], "a/b/b/c") is False


def test_none_of_the_globs_match():
    assert is_member(["pkgs/*", "apps/*"], "challenges/01-wc") is False
