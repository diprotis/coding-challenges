"""Acceptance suite for p03-linetool. Offline, deterministic.

One test per milestone (head-lazy, tail-constant-memory, missing-file, encoding)
plus edge cases. Streams are io.StringIO; files live under tmp_path.

Run:  python3 -m pytest p03-linetool
"""
from __future__ import annotations

import io

from linetool import linetool

ACCESS = "GET /\nPOST /login\nGET /health\nGET /metrics\n"


def _write(tmp_path, name, text, encoding="utf-8"):
    p = tmp_path / name
    p.write_text(text, encoding=encoding)
    return str(p)


# --- Milestone 1: head mode -------------------------------------------------

def test_head_writes_first_n_verbatim(tmp_path):
    path = _write(tmp_path, "access.log", ACCESS)
    out, err = io.StringIO(), io.StringIO()
    rc = linetool(path, mode="head", n=2, out=out, err=err)
    assert rc == 0
    assert out.getvalue() == "GET /\nPOST /login\n"
    assert err.getvalue() == ""


def test_head_n_bigger_than_file_writes_all(tmp_path):
    path = _write(tmp_path, "access.log", ACCESS)
    out, err = io.StringIO(), io.StringIO()
    rc = linetool(path, mode="head", n=99, out=out, err=err)
    assert rc == 0
    assert out.getvalue() == ACCESS


# --- Milestone 2: tail mode -------------------------------------------------

def test_tail_writes_last_n_verbatim(tmp_path):
    path = _write(tmp_path, "access.log", ACCESS)
    out, err = io.StringIO(), io.StringIO()
    rc = linetool(path, mode="tail", n=2, out=out, err=err)
    assert rc == 0
    assert out.getvalue() == "GET /health\nGET /metrics\n"
    assert err.getvalue() == ""


def test_tail_n_bigger_than_file_writes_all(tmp_path):
    path = _write(tmp_path, "access.log", ACCESS)
    out, err = io.StringIO(), io.StringIO()
    rc = linetool(path, mode="tail", n=99, out=out, err=err)
    assert rc == 0
    assert out.getvalue() == ACCESS


# --- Milestone 3: missing file → stderr + exit 2 ----------------------------

def test_missing_file_returns_2_and_writes_stderr(tmp_path):
    missing = str(tmp_path / "nope.log")
    out, err = io.StringIO(), io.StringIO()
    rc = linetool(missing, mode="head", n=5, out=out, err=err)
    assert rc == 2
    assert out.getvalue() == ""          # nothing on stdout
    assert "nope.log" in err.getvalue()  # error names the offending path
    assert err.getvalue() != ""


def test_success_returns_0(tmp_path):
    path = _write(tmp_path, "access.log", ACCESS)
    out, err = io.StringIO(), io.StringIO()
    assert linetool(path, mode="tail", n=1, out=out, err=err) == 0


# --- Milestone 4: encoding honoured -----------------------------------------

def test_utf16_file_read_with_utf16(tmp_path):
    path = _write(tmp_path, "win.log", "café\nnaïve\nrésumé\n", encoding="utf-16")
    out, err = io.StringIO(), io.StringIO()
    rc = linetool(path, mode="head", n=2, out=out, err=err, encoding="utf-16")
    assert rc == 0
    assert out.getvalue() == "café\nnaïve\n"


def test_default_encoding_is_utf8(tmp_path):
    path = _write(tmp_path, "u.log", "café\nrésumé\n")  # utf-8
    out, err = io.StringIO(), io.StringIO()
    rc = linetool(path, mode="head", n=1, out=out, err=err)  # no encoding kwarg
    assert rc == 0
    assert out.getvalue() == "café\n"


# --- Edge cases -------------------------------------------------------------

def test_empty_file_head_writes_nothing(tmp_path):
    path = _write(tmp_path, "empty.log", "")
    out, err = io.StringIO(), io.StringIO()
    rc = linetool(path, mode="head", n=10, out=out, err=err)
    assert rc == 0 and out.getvalue() == "" and err.getvalue() == ""


def test_empty_file_tail_writes_nothing(tmp_path):
    path = _write(tmp_path, "empty.log", "")
    out, err = io.StringIO(), io.StringIO()
    rc = linetool(path, mode="tail", n=10, out=out, err=err)
    assert rc == 0 and out.getvalue() == "" and err.getvalue() == ""


def test_no_final_newline_head_preserved(tmp_path):
    path = _write(tmp_path, "nonl.log", "a\nb\nc")  # last line has no \n
    out, err = io.StringIO(), io.StringIO()
    rc = linetool(path, mode="head", n=5, out=out, err=err)
    assert rc == 0
    assert out.getvalue() == "a\nb\nc"  # verbatim: no newline invented


def test_no_final_newline_tail_preserved(tmp_path):
    path = _write(tmp_path, "nonl.log", "a\nb\nc")
    out, err = io.StringIO(), io.StringIO()
    rc = linetool(path, mode="tail", n=2, out=out, err=err)
    assert rc == 0
    assert out.getvalue() == "b\nc"


def test_n_zero_writes_nothing_head(tmp_path):
    path = _write(tmp_path, "access.log", ACCESS)
    out, err = io.StringIO(), io.StringIO()
    rc = linetool(path, mode="head", n=0, out=out, err=err)
    assert rc == 0 and out.getvalue() == ""


def test_n_zero_writes_nothing_tail(tmp_path):
    path = _write(tmp_path, "access.log", ACCESS)
    out, err = io.StringIO(), io.StringIO()
    rc = linetool(path, mode="tail", n=0, out=out, err=err)
    assert rc == 0 and out.getvalue() == ""


def test_unknown_mode_errors(tmp_path):
    path = _write(tmp_path, "access.log", ACCESS)
    out, err = io.StringIO(), io.StringIO()
    rc = linetool(path, mode="sideways", n=2, out=out, err=err)
    assert rc == 2
    assert out.getvalue() == ""
    assert err.getvalue() != ""
