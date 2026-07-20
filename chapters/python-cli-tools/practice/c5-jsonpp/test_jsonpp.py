"""Judge for c5-jsonpp. Run: python3 -m pytest c5-jsonpp

Challenge judge: includes edge cases the README does not spell out.
"""
from __future__ import annotations

import io
import json

import pytest

from jsonpp import jsonpp


def run(argv, text=""):
    """Drive jsonpp with in-memory streams; return (rc, out, err)."""
    out, err = io.StringIO(), io.StringIO()
    rc = jsonpp(argv, io.StringIO(text), out, err)
    return rc, out.getvalue(), err.getvalue()


def test_pretty_print_default_indent_2():
    rc, out, err = run([], '{"b":1,"a":[1,2]}')
    assert rc == 0
    assert out == '{\n  "b": 1,\n  "a": [\n    1,\n    2\n  ]\n}\n'
    assert err == ""


def test_indent_4():
    rc, out, _ = run(["--indent", "4"], '{"a":1}')
    assert rc == 0
    assert out == '{\n    "a": 1\n}\n'


def test_compact_strips_all_whitespace():
    rc, out, _ = run(["--compact"], '{"b": 1, "a": [1, 2]}')
    assert rc == 0
    assert out == '{"b":1,"a":[1,2]}\n'


def test_reads_from_file(tmp_path):
    p = tmp_path / "data.json"
    p.write_text('{"x": 1}', encoding="utf-8")
    out, err = io.StringIO(), io.StringIO()
    rc = jsonpp([str(p)], io.StringIO(""), out, err)
    assert rc == 0
    assert out.getvalue() == '{\n  "x": 1\n}\n'


def test_reads_from_stdin_when_no_file():
    rc, out, _ = run([], '[1,2,3]')
    assert rc == 0
    assert out == "[\n  1,\n  2,\n  3\n]\n"


def test_key_order_is_preserved():
    # jsonpp reformats, it does not sort — order must survive
    rc, out, _ = run(["--compact"], '{"z":1,"a":2,"m":3}')
    assert rc == 0
    assert out == '{"z":1,"a":2,"m":3}\n'


def test_non_ascii_preserved():
    rc, out, _ = run(["--compact"], '{"city": "café"}')
    assert rc == 0
    # json.dumps escapes non-ASCII by default; accept either escaped or literal
    assert json.loads(out) == {"city": "café"}


def test_invalid_json_returns_1_with_stderr():
    rc, out, err = run([], "{not valid")
    assert rc == 1
    assert out == ""
    assert err != ""


def test_empty_input_is_invalid_json():
    rc, out, err = run([], "")
    assert rc == 1
    assert err != ""


def test_missing_file_returns_1_not_crash(tmp_path):
    missing = str(tmp_path / "nope.json")
    out, err = io.StringIO(), io.StringIO()
    rc = jsonpp([missing], io.StringIO(""), out, err)
    assert rc == 1
    assert err != ""


def test_bad_indent_value_is_exit_2():
    with pytest.raises(SystemExit) as exc:
        run(["--indent", "notint"], "{}")
    assert exc.value.code == 2


# --- hidden edge cases (not enumerated in the README) ---

def test_indent_and_compact_together_is_exit_2():
    with pytest.raises(SystemExit) as exc:
        run(["--indent", "4", "--compact"], "{}")
    assert exc.value.code == 2


def test_indent_and_compact_reversed_order_is_exit_2():
    with pytest.raises(SystemExit) as exc:
        run(["--compact", "--indent", "8"], "{}")
    assert exc.value.code == 2


def test_indent_equal_to_default_with_compact_still_exit_2():
    # The trap: if --indent's default is 2, passing "--indent 2 --compact" must
    # STILL be rejected. (A mutually-exclusive group with default=2 silently
    # lets this through, because argparse treats a value equal to the default as
    # "not present". The fix is default=None or a manual check.)
    with pytest.raises(SystemExit) as exc:
        run(["--indent", "2", "--compact"], "{}")
    assert exc.value.code == 2
