"""Judge for k2a-reencode. Run: python3 -m pytest k2a-reencode"""
from __future__ import annotations

import pytest

from reencode import reencode


def test_utf16_to_utf8_non_ascii():
    # A data feed arrives UTF-16; downstream wants UTF-8.
    src = "café".encode("utf-16")
    assert reencode(src, "utf-16", "utf-8") == b"caf\xc3\xa9"


def test_utf8_to_utf16_matches_stdlib():
    text = "Grüße"
    got = reencode(text.encode("utf-8"), "utf-8", "utf-16")
    assert got == text.encode("utf-16")


def test_round_trip_utf8_utf16_utf8():
    text = "héllo wörld"
    mid = reencode(text.encode("utf-8"), "utf-8", "utf-16")
    back = reencode(mid, "utf-16", "utf-8")
    assert back.decode("utf-8") == text


def test_pure_ascii_passthrough():
    assert reencode(b"hello", "ascii", "utf-8") == b"hello"


def test_empty_input():
    assert reencode(b"", "utf-16", "utf-8") == b""


def test_invalid_source_bytes_raise_unicode_decode_error():
    # 0xff 0xff 0xff is not valid UTF-8 -> the decode step must blow up.
    with pytest.raises(UnicodeDecodeError):
        reencode(b"\xff\xff\xff", "utf-8", "utf-16")


def test_latin1_to_utf8_widens_byte():
    # 'é' is one byte 0xe9 in latin-1, two bytes 0xc3 0xa9 in UTF-8.
    assert reencode(b"caf\xe9", "latin-1", "utf-8") == b"caf\xc3\xa9"
