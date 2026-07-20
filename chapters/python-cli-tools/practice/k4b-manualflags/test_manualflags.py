"""Judge for manualflags. Offline, deterministic, fast.

Run from the practice dir:  python3 -m pytest k4b-manualflags
"""
from __future__ import annotations

import pytest

from manualflags import manualflags


def test_n_takes_next_token_and_rest_are_files():
    # README example 1
    assert manualflags(["-n", "5", "a", "b"]) == {
        "n": 5,
        "verbose": False,
        "files": ["a", "b"],
    }


def test_verbose_flag_and_a_positional():
    # README example 2 — -v consumes no value; n stays None
    assert manualflags(["-v", "x"]) == {
        "n": None,
        "verbose": True,
        "files": ["x"],
    }


def test_dangling_n_is_a_usage_error():
    # README example 3 — -n with nothing after it
    with pytest.raises(SystemExit) as excinfo:
        manualflags(["-n"])
    assert excinfo.value.code == 2


def test_non_integer_value_is_a_usage_error():
    # README example 4 — -n's value must parse as int
    with pytest.raises(SystemExit) as excinfo:
        manualflags(["-n", "notanumber"])
    assert excinfo.value.code == 2


def test_empty_argv_gives_defaults():
    assert manualflags([]) == {"n": None, "verbose": False, "files": []}


def test_negative_value_parses_and_advances_cursor():
    # "-3" is the VALUE of -n (the cursor already advanced past -n), not a flag
    assert manualflags(["-n", "-3", "log.txt"]) == {
        "n": -3,
        "verbose": False,
        "files": ["log.txt"],
    }


def test_flags_and_files_may_interleave():
    assert manualflags(["a", "-v", "b", "-n", "2", "c"]) == {
        "n": 2,
        "verbose": True,
        "files": ["a", "b", "c"],
    }
