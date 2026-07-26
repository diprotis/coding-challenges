"""Judge for k3b-ftail. Offline, deterministic, uses tmp_path only.

Run:  python3 -m pytest k3b-ftail
"""
from __future__ import annotations

from ftail import ftail

LINES = ["alpha", "bravo", "charlie", "delta", "echo"]


def _write(tmp_path, name, text, encoding="utf-8"):
    p = tmp_path / name
    p.write_text(text, encoding=encoding)
    return str(p)


def test_last_n(tmp_path):
    path = _write(tmp_path, "log.txt", "\n".join(LINES) + "\n")
    assert ftail(path, 2) == ["delta", "echo"]


def test_default_n_is_10(tmp_path):
    # 25 numbered lines; default should give the last 10, in order.
    path = _write(tmp_path, "many.txt", "".join(f"line{i}\n" for i in range(25)))
    assert ftail(path) == [f"line{i}" for i in range(15, 25)]


def test_n_bigger_than_file_returns_all_in_order(tmp_path):
    path = _write(tmp_path, "log.txt", "\n".join(LINES) + "\n")
    assert ftail(path, 99) == LINES


def test_n_one(tmp_path):
    path = _write(tmp_path, "log.txt", "\n".join(LINES) + "\n")
    assert ftail(path, 1) == ["echo"]


def test_n_zero_returns_empty(tmp_path):
    path = _write(tmp_path, "log.txt", "\n".join(LINES) + "\n")
    assert ftail(path, 0) == []


def test_negative_n_returns_empty(tmp_path):
    path = _write(tmp_path, "log.txt", "\n".join(LINES) + "\n")
    assert ftail(path, -2) == []


def test_empty_file_returns_empty(tmp_path):
    path = _write(tmp_path, "empty.txt", "")
    assert ftail(path, 3) == []


def test_file_not_ending_in_newline(tmp_path):
    # Last line has no trailing "\n" — it must still be included.
    path = _write(tmp_path, "nonl.txt", "a\nb\nc")
    assert ftail(path, 2) == ["b", "c"]


def test_no_trailing_newlines_in_result(tmp_path):
    path = _write(tmp_path, "log.txt", "\n".join(LINES) + "\n")
    assert all("\n" not in line for line in ftail(path, 5))


def test_blank_lines_preserved(tmp_path):
    # File is 4 lines: "a", "", "b", "" — the last three are "", "b", "".
    path = _write(tmp_path, "blanks.txt", "a\n\nb\n\n")
    assert ftail(path, 3) == ["", "b", ""]


def test_only_line_terminator_stripped(tmp_path):
    path = _write(tmp_path, "ws.txt", "first\n  spaced  \n")
    assert ftail(path, 1) == ["  spaced  "]


def test_non_ascii(tmp_path):
    path = _write(tmp_path, "u.txt", "café\nnaïve\nrésumé\n")
    assert ftail(path, 2) == ["naïve", "résumé"]
