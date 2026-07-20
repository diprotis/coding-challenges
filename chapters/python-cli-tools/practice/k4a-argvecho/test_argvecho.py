"""Judge for argvecho. Offline, deterministic, fast.

Run from the practice dir:  python3 -m pytest k4a-argvecho
"""
from __future__ import annotations

from argvecho import parse_argv


def test_options_and_positionals_interleaved():
    # README example 1
    assert parse_argv(["-a", "x", "-b"]) == {
        "options": ["-a", "-b"],
        "positionals": ["x"],
    }


def test_double_dash_makes_rest_positional():
    # README example 2 — the -- end-of-options marker
    assert parse_argv(["--", "-x"]) == {"options": [], "positionals": ["-x"]}


def test_empty_gives_two_empty_lists():
    # README example 3
    assert parse_argv([]) == {"options": [], "positionals": []}


def test_bare_dash_is_a_positional_not_an_option():
    # README example 4 — bare '-' is the stdin convention, a positional
    assert parse_argv(["-"]) == {"options": [], "positionals": ["-"]}


def test_long_option_kept_verbatim():
    assert parse_argv(["--lines=5", "file.txt"]) == {
        "options": ["--lines=5"],
        "positionals": ["file.txt"],
    }


def test_marker_itself_is_dropped_and_flaggy_tokens_after_it_are_positional():
    assert parse_argv(["-a", "--", "-b", "-"]) == {
        "options": ["-a"],
        "positionals": ["-b", "-"],
    }


def test_only_the_marker():
    assert parse_argv(["--"]) == {"options": [], "positionals": []}


def test_second_double_dash_after_marker_is_a_positional():
    # once we're past the marker, even another '--' is just a positional token
    assert parse_argv(["--", "--"]) == {"options": [], "positionals": ["--"]}
