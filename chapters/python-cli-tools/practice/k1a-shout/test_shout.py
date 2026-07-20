"""Judge for k1a-shout. Run: python3 -m pytest k1a-shout"""
from __future__ import annotations

from shout import shout


def test_basic_lowercase_sentence():
    assert shout("error: disk full") == "ERROR: DISK FULL"


def test_already_upper_is_unchanged():
    assert shout("HELLO") == "HELLO"


def test_empty_string():
    assert shout("") == ""


def test_non_ascii_uppercases():
    assert shout("café") == "CAFÉ"


def test_newlines_preserved():
    # A filter must not add or drop lines: same newline structure in and out.
    assert shout("a\nb\n") == "A\nB\n"


def test_mixed_case_and_digits():
    # Digits and punctuation have no upper form; they pass through untouched.
    assert shout("Log42: ok!") == "LOG42: OK!"


def test_returns_str():
    assert isinstance(shout("x"), str)
