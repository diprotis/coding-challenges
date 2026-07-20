"""Judge for k5c-notectl. Run: python3 -m pytest k5c-notectl"""
from __future__ import annotations

import pytest

from notectl import notectl


def store(tmp_path):
    return str(tmp_path / "notes.txt")


def test_add_then_list(tmp_path, capsys):
    sp = store(tmp_path)
    assert notectl(["add", "buy milk"], sp) == 0
    assert notectl(["add", "call bob"], sp) == 0
    assert notectl(["list"], sp) == 0
    out = capsys.readouterr().out
    assert out == "1. buy milk\n2. call bob\n"


def test_list_on_missing_store_is_empty_and_zero(tmp_path, capsys):
    # file was never created — treat as no notes, don't crash
    assert notectl(["list"], store(tmp_path)) == 0
    assert capsys.readouterr().out == ""


def test_done_marks_note(tmp_path, capsys):
    sp = store(tmp_path)
    notectl(["add", "buy milk"], sp)
    notectl(["add", "call bob"], sp)
    assert notectl(["done", "1"], sp) == 0
    notectl(["list"], sp)
    out = capsys.readouterr().out
    assert out == "1. [x] buy milk\n2. call bob\n"


def test_done_second_note(tmp_path, capsys):
    sp = store(tmp_path)
    notectl(["add", "a"], sp)
    notectl(["add", "b"], sp)
    assert notectl(["done", "2"], sp) == 0
    notectl(["list"], sp)
    assert capsys.readouterr().out == "1. a\n2. [x] b\n"


def test_done_is_idempotent(tmp_path, capsys):
    sp = store(tmp_path)
    notectl(["add", "buy milk"], sp)
    assert notectl(["done", "1"], sp) == 0
    assert notectl(["done", "1"], sp) == 0  # again — still fine
    notectl(["list"], sp)
    # not double-prefixed
    assert capsys.readouterr().out == "1. [x] buy milk\n"


def test_done_out_of_range_returns_1(tmp_path, capsys):
    sp = store(tmp_path)
    notectl(["add", "only one"], sp)
    rc = notectl(["done", "9"], sp)
    assert rc == 1
    # a runtime error message goes to stderr, not stdout
    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err != ""


def test_done_on_empty_store_returns_1(tmp_path):
    assert notectl(["done", "1"], store(tmp_path)) == 1


def test_no_subcommand_is_exit_2(tmp_path):
    with pytest.raises(SystemExit) as exc:
        notectl([], store(tmp_path))
    assert exc.value.code == 2


def test_unknown_subcommand_is_exit_2(tmp_path):
    with pytest.raises(SystemExit) as exc:
        notectl(["delete", "1"], store(tmp_path))
    assert exc.value.code == 2


def test_done_non_integer_is_exit_2(tmp_path):
    sp = store(tmp_path)
    notectl(["add", "x"], sp)
    with pytest.raises(SystemExit) as exc:
        notectl(["done", "notanumber"], sp)
    assert exc.value.code == 2


def test_non_ascii_note_roundtrips(tmp_path, capsys):
    sp = store(tmp_path)
    notectl(["add", "réserver le café"], sp)
    notectl(["list"], sp)
    assert capsys.readouterr().out == "1. réserver le café\n"


def test_add_returns_zero(tmp_path):
    assert notectl(["add", "hello"], store(tmp_path)) == 0
