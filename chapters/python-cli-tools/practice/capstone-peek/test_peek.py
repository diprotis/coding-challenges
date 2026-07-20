"""Acceptance suite for the capstone `peek`. Run: python3 -m pytest capstone-peek

This is the capstone, so it is thorough. It tests two layers:
  - inspect(...)  — the pure-ish logic, fed paths / in-memory streams
  - main(argv)    — the CLI contract: stdout, stderr, and exit codes

Fully offline and deterministic: real files under tmp_path, io.BytesIO/StringIO
for streams, capsys for captured output, monkeypatch for stdin. No packaging or
zipapp is exercised here (that can't be unit-tested cleanly) — SOLUTION_NOTES.md
documents the real ship commands instead.
"""
from __future__ import annotations

import io

import pytest

from peek import inspect, main


# ---------------------------------------------------------------- inspect()

def test_text_report_has_size_and_head(tmp_path):
    p = tmp_path / "notes.txt"
    p.write_text("line1\nline2\nline3\nline4\nline5\nline6\n", encoding="utf-8")
    report = inspect(str(p))
    first = report.splitlines()[0]
    assert "notes.txt" in first
    assert "36 bytes" in first        # 6 lines x "lineN\n" = 36 bytes
    assert "text" in first
    # default is 5 head lines
    body = report.splitlines()[1:]
    assert body == ["line1", "line2", "line3", "line4", "line5"]


def test_binary_report_says_binary_and_shows_hex(tmp_path):
    p = tmp_path / "blob.bin"
    p.write_bytes(b"\x89PNG\r\n\x1a\n\x00\x00\x00hello")  # NUL bytes -> binary
    report = inspect(str(p))
    first = report.splitlines()[0]
    assert "binary" in first
    # hex preview: the first row starts at offset 00000000 and shows hex pairs
    body = report.splitlines()[1]
    assert body.startswith("00000000")
    assert "89 50 4e 47" in body      # \x89 P N G in hex


def test_lines_limits_text_output(tmp_path):
    p = tmp_path / "many.txt"
    p.write_text("a\nb\nc\nd\ne\nf\ng\n", encoding="utf-8")
    report = inspect(str(p), lines=2)
    body = report.splitlines()[1:]
    assert body == ["a", "b"]


def test_force_hex_on_text_file(tmp_path):
    p = tmp_path / "plain.txt"
    p.write_text("abc\n", encoding="utf-8")
    report = inspect(str(p), lines=1, force_hex=True)
    first = report.splitlines()[0]
    # still correctly identified as text in the header...
    assert "text" in first
    # ...but the body is a hex preview because we forced it
    body = report.splitlines()[1]
    assert body.startswith("00000000")
    assert "61 62 63" in body          # a b c


def test_non_ascii_text_is_text_not_binary(tmp_path):
    p = tmp_path / "accents.txt"
    p.write_text("café\nrésumé\n", encoding="utf-8")
    report = inspect(str(p), lines=2)
    assert "text" in report.splitlines()[0]
    assert report.splitlines()[1:] == ["café", "résumé"]


def test_inspect_accepts_a_stream(tmp_path):
    # No FILE means stdin; the logic must also accept an open stream directly.
    report = inspect(io.StringIO("alpha\nbeta\ngamma\n"), lines=2)
    body = report.splitlines()[1:]
    assert body == ["alpha", "beta"]


def test_inspect_stream_binary(tmp_path):
    report = inspect(io.BytesIO(b"\x00\x01\x02\x03"), lines=1)
    assert "binary" in report.splitlines()[0]


# ---------------------------------------------------------------- main(argv)

def test_main_text_file_prints_report_exit_0(tmp_path, capsys):
    p = tmp_path / "f.txt"
    p.write_text("hello\nworld\n", encoding="utf-8")
    code = main([str(p)])
    out = capsys.readouterr().out
    assert code == 0
    assert "f.txt" in out
    assert "text" in out
    assert "hello" in out


def test_main_n_flag_limits_lines(tmp_path, capsys):
    p = tmp_path / "f.txt"
    p.write_text("a\nb\nc\nd\n", encoding="utf-8")
    code = main(["-n", "2", str(p)])
    out = capsys.readouterr().out
    assert code == 0
    body = out.splitlines()[1:]
    assert body == ["a", "b"]


def test_main_hex_flag_on_text(tmp_path, capsys):
    p = tmp_path / "f.txt"
    p.write_text("abc\n", encoding="utf-8")
    main(["--hex", "-n", "1", str(p)])
    out = capsys.readouterr().out
    assert "61 62 63" in out            # forced hex of "abc"


def test_main_missing_file_exit_1_stderr(tmp_path, capsys):
    missing = str(tmp_path / "ghost.txt")
    code = main([missing])
    captured = capsys.readouterr()
    assert code == 1                    # file error
    assert captured.out == ""           # nothing on stdout
    assert "ghost.txt" in captured.err  # diagnostic names the file, on stderr


def test_main_reads_stdin_when_no_file(monkeypatch, capsys):
    # No FILE -> read stdin. peek reads sys.stdin.buffer (raw bytes).
    class FakeStdin:
        buffer = io.BytesIO(b"from\npipe\nthird\n")
    monkeypatch.setattr("sys.stdin", FakeStdin)
    code = main(["-n", "2"])
    out = capsys.readouterr().out
    assert code == 0
    assert "<stdin>" in out
    body = out.splitlines()[1:]
    assert body == ["from", "pipe"]


def test_main_bad_usage_exit_2(tmp_path):
    # argparse rejects a non-int -n with SystemExit(2), the usage-error code.
    p = tmp_path / "f.txt"
    p.write_text("x\n", encoding="utf-8")
    with pytest.raises(SystemExit) as e:
        main(["-n", "notanumber", str(p)])
    assert e.value.code == 2


def test_main_help_exit_0():
    # -h prints help and exits 0 (argparse convention).
    with pytest.raises(SystemExit) as e:
        main(["-h"])
    assert e.value.code == 0


def test_main_large_file_is_lazy(tmp_path, capsys):
    # Proxy for "reads large files without slurping": a 5000-line file with
    # -n 3 must return only 3 body lines (and, in practice, near-instantly
    # because peek reads a capped sample, not the whole file).
    p = tmp_path / "big.txt"
    p.write_text("\n".join(f"line{i:05d}" for i in range(5000)) + "\n",
                 encoding="utf-8")
    code = main(["-n", "3", str(p)])
    out = capsys.readouterr().out
    assert code == 0
    header = out.splitlines()[0]
    assert "50000 bytes" in header       # honest full size, though we didn't read it all
    body = out.splitlines()[1:]
    assert len(body) == 3                # only 3 lines emitted
    assert body == ["line00000", "line00001", "line00002"]
