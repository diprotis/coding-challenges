"""Judge for k5b-csvcut. Run: python3 -m pytest k5b-csvcut"""
from __future__ import annotations

import io

import pytest

from csvcut import csvcut

SAMPLE = (
    "name,note,city\n"
    'Ada,"Lovelace, Ada",London\n'
    "Alan,Turing,Bletchley\n"
)


def run(argv, text=""):
    """Call csvcut with an in-memory stdin/stdout; return (rc, stdout_text)."""
    out = io.StringIO()
    rc = csvcut(argv, io.StringIO(text), out)
    return rc, out.getvalue()


def test_select_two_columns():
    rc, out = run(["-f", "1,3"], SAMPLE)
    assert rc == 0
    assert out == "name,city\nAda,London\nAlan,Bletchley\n"


def test_quoted_comma_is_not_split():
    # Column 2 of row 2 is "Lovelace, Ada" — the comma is inside the field.
    rc, out = run(["-f", "1,2"], SAMPLE)
    assert rc == 0
    # csv.writer re-quotes the field because it contains a comma
    assert out == 'name,note\nAda,"Lovelace, Ada"\nAlan,Turing\n'


def test_columns_come_out_in_requested_order():
    rc, out = run(["-f", "3,1"], SAMPLE)
    assert rc == 0
    assert out == "city,name\nLondon,Ada\nBletchley,Alan\n"


def test_long_option_name():
    rc, out = run(["--fields", "1"], SAMPLE)
    assert rc == 0
    assert out == "name\nAda\nAlan\n"


def test_reads_from_stdin_when_no_file():
    rc, out = run(["-f", "2"], SAMPLE)
    assert rc == 0
    assert out == 'note\n"Lovelace, Ada"\nTuring\n'


def test_reads_from_file_positional(tmp_path):
    p = tmp_path / "contacts.csv"
    p.write_text(SAMPLE, encoding="utf-8")
    out = io.StringIO()
    rc = csvcut(["-f", "1,3", str(p)], io.StringIO(""), out)
    assert rc == 0
    assert out.getvalue() == "name,city\nAda,London\nAlan,Bletchley\n"


def test_empty_input_produces_empty_output():
    rc, out = run(["-f", "1"], "")
    assert rc == 0
    assert out == ""


def test_bad_fields_value_is_exit_2():
    with pytest.raises(SystemExit) as exc:
        run(["-f", "abc"], SAMPLE)
    assert exc.value.code == 2


def test_missing_required_fields_is_exit_2():
    with pytest.raises(SystemExit) as exc:
        run([], SAMPLE)
    assert exc.value.code == 2


def test_bad_fields_message_on_stderr(capsys):
    with pytest.raises(SystemExit):
        run(["-f", "1,x,3"], SAMPLE)
    captured = capsys.readouterr()
    assert "usage" in captured.err.lower()


def test_field_out_of_range_is_exit_2():
    # asking for column 9 of a 3-column CSV is a usage error via parser.error()
    with pytest.raises(SystemExit) as exc:
        run(["-f", "9"], SAMPLE)
    assert exc.value.code == 2


def test_zero_or_negative_field_is_exit_2():
    with pytest.raises(SystemExit) as exc:
        run(["-f", "0"], SAMPLE)
    assert exc.value.code == 2
