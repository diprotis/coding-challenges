"""Judge for c3-chunkcopy. Offline, deterministic, uses tmp_path only.

Challenge judge: exercises edge cases the README does not spell out.

Run:  python3 -m pytest c3-chunkcopy
"""
from __future__ import annotations

from chunkcopy import chunkcopy


def _write_bytes(tmp_path, name, data):
    p = tmp_path / name
    p.write_bytes(data)
    return str(p)


def test_byte_exact_binary_copy(tmp_path):
    # Every byte value 0..255, repeated — includes non-text bytes like 0x00, 0xff.
    blob = bytes(range(256)) * 500
    src = _write_bytes(tmp_path, "src.bin", blob)
    dst = str(tmp_path / "dst.bin")
    n = chunkcopy(src, dst, chunk_size=65536)
    assert n == len(blob)
    assert (tmp_path / "dst.bin").read_bytes() == blob


def test_returns_correct_byte_count(tmp_path):
    blob = b"\x00\xff\x10\x80" * 1234
    src = _write_bytes(tmp_path, "src.bin", blob)
    dst = str(tmp_path / "dst.bin")
    assert chunkcopy(src, dst) == len(blob)


def test_chunk_size_does_not_divide_file_evenly(tmp_path):
    # 1000 bytes copied 7 at a time -> last chunk is a partial 6 bytes.
    blob = bytes((i * 31) % 256 for i in range(1000))
    src = _write_bytes(tmp_path, "odd.bin", blob)
    dst = str(tmp_path / "odd_copy.bin")
    n = chunkcopy(src, dst, chunk_size=7)
    assert n == 1000
    assert (tmp_path / "odd_copy.bin").read_bytes() == blob


def test_chunk_size_larger_than_file(tmp_path):
    blob = b"\x01\x02\x03"
    src = _write_bytes(tmp_path, "tiny.bin", blob)
    dst = str(tmp_path / "tiny_copy.bin")
    n = chunkcopy(src, dst, chunk_size=65536)
    assert n == 3
    assert (tmp_path / "tiny_copy.bin").read_bytes() == blob


def test_chunk_size_exactly_divides_file(tmp_path):
    blob = b"ABCD" * 16  # 64 bytes, chunk 16 -> exactly 4 full chunks, no partial
    src = _write_bytes(tmp_path, "even.bin", blob)
    dst = str(tmp_path / "even_copy.bin")
    n = chunkcopy(src, dst, chunk_size=16)
    assert n == 64
    assert (tmp_path / "even_copy.bin").read_bytes() == blob


def test_empty_file_creates_empty_dst_returns_zero(tmp_path):
    src = _write_bytes(tmp_path, "empty.bin", b"")
    dst = str(tmp_path / "empty_copy.bin")
    n = chunkcopy(src, dst, chunk_size=4096)
    assert n == 0
    dst_p = tmp_path / "empty_copy.bin"
    assert dst_p.exists()
    assert dst_p.read_bytes() == b""


def test_bytes_that_are_not_valid_utf8(tmp_path):
    # 0x80..0x8f are invalid as standalone UTF-8; a text-mode copy would choke.
    blob = bytes(range(0x80, 0x90)) * 100
    src = _write_bytes(tmp_path, "raw.bin", blob)
    dst = str(tmp_path / "raw_copy.bin")
    n = chunkcopy(src, dst, chunk_size=13)  # awkward size on purpose
    assert n == len(blob)
    assert (tmp_path / "raw_copy.bin").read_bytes() == blob


def test_overwrites_existing_dst(tmp_path):
    blob = b"\xde\xad\xbe\xef" * 10
    src = _write_bytes(tmp_path, "src.bin", blob)
    dst = _write_bytes(tmp_path, "dst.bin", b"stale-old-contents-longer-than-src")
    n = chunkcopy(src, dst, chunk_size=8)
    assert n == len(blob)
    assert (tmp_path / "dst.bin").read_bytes() == blob
