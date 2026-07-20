"""Judge for c1-errcat. Run: python3 -m pytest c1-errcat

Uses tmp_path for real files and io.StringIO for stdout/stderr, so it is fully
offline and deterministic. Some cases are NOT enumerated in the README — a
challenge judge probes the corners the brief only implies.
"""
from __future__ import annotations

import io

from errcat import errcat


def _write(tmp_path, name, content):
    p = tmp_path / name
    p.write_text(content, encoding="utf-8")
    return str(p)


def test_concatenates_in_order(tmp_path):
    a = _write(tmp_path, "greeting.txt", "hello\n")
    b = _write(tmp_path, "name.txt", "world\n")
    out, err = io.StringIO(), io.StringIO()
    code = errcat([a, b], out, err)
    assert out.getvalue() == "hello\nworld\n"
    assert err.getvalue() == ""
    assert code == 0


def test_order_is_argument_order_not_sorted(tmp_path):
    a = _write(tmp_path, "a.txt", "AAA\n")
    b = _write(tmp_path, "b.txt", "BBB\n")
    out, err = io.StringIO(), io.StringIO()
    # pass b before a: output must follow the given order
    code = errcat([b, a], out, err)
    assert out.getvalue() == "BBB\nAAA\n"
    assert code == 0


def test_empty_paths_returns_zero_and_writes_nothing(tmp_path):
    out, err = io.StringIO(), io.StringIO()
    code = errcat([], out, err)
    assert out.getvalue() == ""
    assert err.getvalue() == ""
    assert code == 0


def test_single_missing_file(tmp_path):
    missing = str(tmp_path / "nope.txt")
    out, err = io.StringIO(), io.StringIO()
    code = errcat([missing], out, err)
    assert out.getvalue() == ""          # nothing emitted for a bad path
    assert code == 1                     # failure reported
    assert "nope.txt" in err.getvalue()  # diagnostic names the offender


def test_missing_file_writes_one_diagnostic_line(tmp_path):
    missing = str(tmp_path / "gone.txt")
    out, err = io.StringIO(), io.StringIO()
    errcat([missing], out, err)
    lines = err.getvalue().splitlines()
    assert len(lines) == 1               # exactly one line per failing path


# --- corners the README only implies -------------------------------------

def test_good_files_survive_a_bad_one_in_the_middle(tmp_path):
    # HIDDEN edge: a failure in the middle must not suppress the files around it.
    a = _write(tmp_path, "a.txt", "alpha\n")
    b = _write(tmp_path, "b.txt", "beta\n")
    missing = str(tmp_path / "ghost.txt")
    out, err = io.StringIO(), io.StringIO()
    code = errcat([a, missing, b], out, err)
    assert out.getvalue() == "alpha\nbeta\n"   # both good files still emitted
    assert "ghost.txt" in err.getvalue()
    assert code == 1


def test_multiple_failures_still_return_one(tmp_path):
    g1 = str(tmp_path / "g1.txt")
    g2 = str(tmp_path / "g2.txt")
    ok = _write(tmp_path, "ok.txt", "ok\n")
    out, err = io.StringIO(), io.StringIO()
    code = errcat([g1, ok, g2], out, err)
    assert out.getvalue() == "ok\n"
    assert code == 1                     # 1, not 2 — it's a boolean-ish status
    assert "g1.txt" in err.getvalue() and "g2.txt" in err.getvalue()


def test_directory_is_treated_as_a_failure(tmp_path):
    # HIDDEN edge: a directory is unreadable-as-a-file -> OSError, not a crash.
    d = tmp_path / "adir"
    d.mkdir()
    out, err = io.StringIO(), io.StringIO()
    code = errcat([str(d)], out, err)
    assert out.getvalue() == ""
    assert code == 1
    assert err.getvalue() != ""          # some diagnostic was written


def test_error_text_never_lands_in_stdout(tmp_path):
    # The whole point: stdout stays clean so `> merged.conf` isn't corrupted.
    ok = _write(tmp_path, "ok.txt", "data\n")
    missing = str(tmp_path / "missing.txt")
    out, err = io.StringIO(), io.StringIO()
    errcat([ok, missing], out, err)
    assert out.getvalue() == "data\n"    # exactly the good data, no error text
