"""Fixture integrity: the downloaded test.txt must match the challenge's published counts."""

from pathlib import Path

FIXTURE = Path(__file__).parent / "fixtures" / "test.txt"


def test_fixture_matches_published_byte_count():
    assert FIXTURE.stat().st_size == 342190


def test_fixture_matches_published_line_count():
    assert FIXTURE.read_bytes().count(b"\n") == 7145

