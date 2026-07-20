"""Judge for k3a-fhead. Offline, deterministic, uses tmp_path only.

Run:  python3 -m pytest k3a-fhead
"""
from __future__ import annotations

from fhead import fhead

LINES = ["alpha", "bravo", "charlie", "delta", "echo"]


def _write(tmp_path, name, text, encoding="utf-8"):
    p = tmp_path / name
    p.write_text(text, encoding=encoding)
    return str(p)


def test_first_n_of_many(tmp_path):
    path = _write(tmp_path, "big.txt", "\n".join(LINES) + "\n")
    assert fhead(path, 3) == ["alpha", "bravo", "charlie"]


def test_default_n_is_10(tmp_path):
    # 25 numbered lines; default should give the first 10.
    path = _write(tmp_path, "many.txt", "".join(f"line{i}\n" for i in range(25)))
    assert fhead(path) == [f"line{i}" for i in range(10)]


def test_n_bigger_than_file_returns_all(tmp_path):
    path = _write(tmp_path, "big.txt", "\n".join(LINES) + "\n")
    assert fhead(path, 99) == LINES


def test_n_zero_returns_empty(tmp_path):
    path = _write(tmp_path, "big.txt", "\n".join(LINES) + "\n")
    assert fhead(path, 0) == []


def test_negative_n_returns_empty(tmp_path):
    path = _write(tmp_path, "big.txt", "\n".join(LINES) + "\n")
    assert fhead(path, -3) == []


def test_empty_file_returns_empty(tmp_path):
    path = _write(tmp_path, "empty.txt", "")
    assert fhead(path, 5) == []


def test_no_trailing_newlines_in_result(tmp_path):
    path = _write(tmp_path, "big.txt", "\n".join(LINES) + "\n")
    assert all("\n" not in line for line in fhead(path, 5))


def test_last_line_without_final_newline(tmp_path):
    # File does not end in "\n"; the final line must still come back.
    path = _write(tmp_path, "nonl.txt", "a\nb\nc")
    assert fhead(path, 5) == ["a", "b", "c"]


def test_blank_lines_preserved(tmp_path):
    path = _write(tmp_path, "blanks.txt", "a\n\nb\n")
    assert fhead(path, 5) == ["a", "", "b"]


def test_only_line_terminator_stripped_not_other_whitespace(tmp_path):
    path = _write(tmp_path, "ws.txt", "  hi  \n\ttabbed\n")
    assert fhead(path, 2) == ["  hi  ", "\ttabbed"]


def test_non_ascii(tmp_path):
    path = _write(tmp_path, "u.txt", "café\nnaïve\nrésumé\n")
    assert fhead(path, 2) == ["café", "naïve"]
