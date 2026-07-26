"""Judge for c2-safewrite. Run: python3 -m pytest c2-safewrite

Challenge judge: it checks behaviour the README does not spell out (leftover
temp files, atomicity of a failed write, the encoding actually being honoured).
"""
from __future__ import annotations

import os

import pytest

from safewrite import safewrite


def test_exact_content(tmp_path):
    p = tmp_path / "config.ini"
    safewrite(str(p), "key = value\n")
    assert p.read_text(encoding="utf-8") == "key = value\n"


def test_overwrites_existing_file(tmp_path):
    p = tmp_path / "config.ini"
    p.write_text("OLD CONTENT", encoding="utf-8")
    safewrite(str(p), "NEW CONTENT")
    assert p.read_text(encoding="utf-8") == "NEW CONTENT"


def test_non_ascii_round_trips(tmp_path):
    p = tmp_path / "notes.txt"
    text = "café — résumé — Grüße — 日本語"
    safewrite(str(p), text)
    assert p.read_text(encoding="utf-8") == text


def test_empty_content(tmp_path):
    p = tmp_path / "empty.txt"
    safewrite(str(p), "")
    assert p.read_text(encoding="utf-8") == ""


def test_honours_given_encoding(tmp_path):
    # Written as UTF-16: the raw bytes must be the UTF-16 encoding, and it must
    # read back correctly only when decoded as UTF-16.
    p = tmp_path / "u16.txt"
    text = "héllo"
    safewrite(str(p), text, encoding="utf-16")
    assert p.read_bytes() == text.encode("utf-16")
    assert p.read_text(encoding="utf-16") == text


def test_no_leftover_temp_files_after_success(tmp_path):
    # Atomic-write tools stage a temp file then rename. After a SUCCESSFUL write
    # the directory must contain only the target — no stray temp files.
    p = tmp_path / "clean.txt"
    safewrite(str(p), "done")
    assert [e.name for e in os.scandir(tmp_path)] == ["clean.txt"]


def test_failed_write_leaves_no_temp_and_keeps_original(tmp_path):
    # 'é' cannot be encoded as ASCII -> the write must fail. Atomicity means:
    # the pre-existing file is untouched, and no half-written temp file is left.
    p = tmp_path / "config.ini"
    p.write_text("ORIGINAL", encoding="utf-8")
    with pytest.raises(UnicodeEncodeError):
        safewrite(str(p), "café", encoding="ascii")
    assert p.read_text(encoding="utf-8") == "ORIGINAL"
    assert [e.name for e in os.scandir(tmp_path)] == ["config.ini"]


def test_preserves_newlines_verbatim(tmp_path):
    # No universal-newline surprises: what you pass is what lands on disk.
    p = tmp_path / "nl.txt"
    safewrite(str(p), "a\nb\nc\n")
    assert p.read_bytes() == b"a\nb\nc\n"


def test_returns_none(tmp_path):
    p = tmp_path / "r.txt"
    assert safewrite(str(p), "x") is None
