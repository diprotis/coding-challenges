"""Judge for the checkrun challenge. Offline, deterministic, fast.

Behavioural only: we assert exit code + what landed on stdout/stderr, never how you
structured it. Includes edge cases the README does not enumerate.

Run from the practice dir:  python3 -m pytest c4-checkrun
"""
from __future__ import annotations

import io

from checkrun import checkrun


def run(argv):
    """Invoke checkrun with fresh in-memory streams; return (code, out, err)."""
    out, err = io.StringIO(), io.StringIO()
    code = checkrun(argv, out, err)
    return code, out.getvalue(), err.getvalue()


# --- pass path (even-length NAME) ------------------------------------------

def test_even_length_name_passes_to_stdout_exit_0():
    code, out, err = run(["deploy"])  # len 6 -> even -> pass
    assert code == 0
    assert out == "PASS: deploy\n"
    assert err == ""


def test_quiet_suppresses_pass_line_but_still_exit_0():
    code, out, err = run(["-q", "deploy"])
    assert code == 0
    assert out == ""
    assert err == ""


# --- fail path (odd-length NAME) -------------------------------------------

def test_odd_length_name_fails_to_stderr_exit_1():
    code, out, err = run(["lint"])  # len 4 is even... use an odd one below
    # (guard against a bad test: 'lint' is 4, even) -> use explicit odd name
    code, out, err = run(["build"])  # len 5 -> odd -> fail
    assert code == 1
    assert out == ""
    assert err == "FAIL: build\n"


def test_fail_reports_on_stderr_even_with_quiet():
    # -q silences the PASS line, but a FAIL must always be reported on stderr.
    code, out, err = run(["-q", "build"])  # len 5 -> odd -> fail
    assert code == 1
    assert out == ""
    assert "FAIL: build" in err


# --- usage errors (exit 2) -------------------------------------------------

def test_missing_name_is_usage_error_exit_2():
    code, out, err = run([])
    assert code == 2
    assert out == ""
    assert err != ""  # a usage line went to stderr


def test_quiet_without_name_is_still_usage_error():
    code, out, err = run(["-q"])
    assert code == 2
    assert out == ""
    assert err != ""


# --- hidden edges (not enumerated in the README) ---------------------------

def test_unknown_flag_is_usage_error_exit_2():
    code, out, err = run(["-x", "deploy"])
    assert code == 2
    assert out == ""
    assert err != ""


def test_two_positionals_is_usage_error_exit_2():
    # exactly one NAME is required; two names is a malformed invocation
    code, out, err = run(["alpha", "beta"])
    assert code == 2
    assert out == ""


def test_empty_name_counts_as_even_length():
    # "" has length 0, which is even -> pass. Edge, but consistent with the rule.
    code, out, err = run([""])
    assert code == 0
    assert out == "PASS: \n"
    assert err == ""
