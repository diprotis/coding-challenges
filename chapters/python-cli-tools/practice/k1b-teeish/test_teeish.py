"""Judge for k1b-teeish. Run: python3 -m pytest k1b-teeish"""
from __future__ import annotations

import io

from teeish import teeish


def test_writes_and_returns_same_value():
    buf = io.StringIO()
    returned = teeish("run started\n", buf)
    assert buf.getvalue() == "run started\n"
    assert returned == "run started\n"


def test_all_three_equal():
    # input == what was written == what was returned
    text = "the answer\n"
    buf = io.StringIO()
    returned = teeish(text, buf)
    assert text == buf.getvalue() == returned


def test_empty_input_writes_nothing():
    buf = io.StringIO()
    returned = teeish("", buf)
    assert buf.getvalue() == ""
    assert returned == ""


def test_multiline_copied_verbatim():
    text = "line1\nline2\nline3\n"
    buf = io.StringIO()
    returned = teeish(text, buf)
    assert buf.getvalue() == text
    assert returned == text


def test_no_extra_newline_added():
    # Must use write(), not print(): no trailing newline injected.
    buf = io.StringIO()
    teeish("no newline here", buf)
    assert buf.getvalue() == "no newline here"


def test_returns_str():
    assert isinstance(teeish("x", io.StringIO()), str)
