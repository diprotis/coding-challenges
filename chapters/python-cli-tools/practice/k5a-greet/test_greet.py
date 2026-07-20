"""Judge for k5a-greet. Run: python3 -m pytest k5a-greet"""
from __future__ import annotations

import argparse

import pytest

from greet import build_parser, greet


def test_basic():
    assert greet(["ada"]) == "Hello, ada!"


def test_upper_flag():
    assert greet(["ada", "--upper"]) == "HELLO, ADA!"
    assert greet(["ada", "-u"]) == "HELLO, ADA!"


def test_times_repeats_joined_by_newline():
    assert greet(["ada", "-n", "3"]) == "Hello, ada!\nHello, ada!\nHello, ada!"


def test_times_long_option():
    assert greet(["ada", "--times", "2"]) == "Hello, ada!\nHello, ada!"


def test_upper_and_times_combine():
    assert greet(["ada", "-u", "-n", "2"]) == "HELLO, ADA!\nHELLO, ADA!"


def test_default_times_is_one():
    # exactly one line, no trailing newline
    out = greet(["bob"])
    assert out == "Hello, bob!"
    assert "\n" not in out


def test_other_name():
    assert greet(["Grace", "-u"]) == "HELLO, GRACE!"


def test_missing_name_is_exit_2():
    # argparse prints usage to stderr and exits 2 for a missing required positional
    with pytest.raises(SystemExit) as exc:
        greet([])
    assert exc.value.code == 2


def test_help_is_exit_0():
    with pytest.raises(SystemExit) as exc:
        greet(["-h"])
    assert exc.value.code == 0


def test_bad_int_for_times_is_exit_2():
    with pytest.raises(SystemExit) as exc:
        greet(["ada", "-n", "notanint"])
    assert exc.value.code == 2


def test_build_parser_returns_a_parser():
    assert isinstance(build_parser(), argparse.ArgumentParser)


def test_missing_name_message_goes_to_stderr(capsys):
    with pytest.raises(SystemExit):
        greet([])
    captured = capsys.readouterr()
    assert captured.out == ""
    assert "usage" in captured.err.lower()
