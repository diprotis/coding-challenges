"""Judge for k2b-hexpeek. Run: python3 -m pytest k2b-hexpeek"""
from __future__ import annotations

from hexpeek import hexpeek


def _write(tmp_path, name, data: bytes) -> str:
    p = tmp_path / name
    p.write_bytes(data)
    return str(p)


def test_known_bytes_to_known_hex(tmp_path):
    p = _write(tmp_path, "class.bin", b"\xca\xfe\xba\xbe")
    assert hexpeek(p) == "ca fe ba be"


def test_png_magic_number(tmp_path):
    # The real 8-byte PNG signature. hexpeek is how you'd eyeball it.
    p = _write(tmp_path, "img.png", b"\x89PNG\r\n\x1a\n")
    assert hexpeek(p) == "89 50 4e 47 0d 0a 1a 0a"


def test_n_smaller_than_file(tmp_path):
    p = _write(tmp_path, "data.bin", bytes(range(1, 9)))  # 01..08
    assert hexpeek(p, 4) == "01 02 03 04"


def test_n_larger_than_file_returns_only_what_exists(tmp_path):
    p = _write(tmp_path, "short.bin", b"\x01\x02\x03")
    assert hexpeek(p, 100) == "01 02 03"


def test_n_zero_is_empty_string(tmp_path):
    p = _write(tmp_path, "any.bin", b"\x01\x02\x03")
    assert hexpeek(p, 0) == ""


def test_empty_file_is_empty_string(tmp_path):
    p = _write(tmp_path, "empty.bin", b"")
    assert hexpeek(p) == ""


def test_default_n_is_16(tmp_path):
    p = _write(tmp_path, "twenty.bin", bytes(range(20)))  # 00..13
    out = hexpeek(p)  # default n=16
    assert out == "00 01 02 03 04 05 06 07 08 09 0a 0b 0c 0d 0e 0f"
    assert len(out.split()) == 16


def test_high_bytes_are_two_digit_lowercase(tmp_path):
    # 0x0a must render "0a" (padded), 0xff must render "ff" (lowercase).
    p = _write(tmp_path, "hi.bin", b"\x0a\xff\x00")
    assert hexpeek(p) == "0a ff 00"


def test_binary_mode_preserves_crlf(tmp_path):
    # Text mode would translate \r\n -> \n and corrupt the peek. Binary must not.
    p = _write(tmp_path, "crlf.bin", b"a\r\nb")
    assert hexpeek(p) == "61 0d 0a 62"
