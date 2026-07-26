"""Judge for c7-entryshim. Run: python3 -m pytest c7-entryshim

The judge writes throwaway helper modules under tmp_path, puts that dir on
sys.path via monkeypatch, and points `spec` at them — so run_entry must resolve
by import (not by file path). Includes edge cases the README does NOT spell out.
"""
from __future__ import annotations

import io
import textwrap

from entryshim import run_entry


def _make_module(tmp_path, monkeypatch, name, body):
    """Create an importable helper module on sys.path and return its import name."""
    (tmp_path / f"{name}.py").write_text(textwrap.dedent(body))
    monkeypatch.syspath_prepend(str(tmp_path))
    return name


def test_returns_int_return_value(tmp_path, monkeypatch):
    mod = _make_module(tmp_path, monkeypatch, "esh_len", '''
        def main(argv, out, err):
            out.write("got %d\\n" % len(argv))
            return len(argv)
    ''')
    out, err = io.StringIO(), io.StringIO()
    code = run_entry(f"{mod}:main", ["a", "b", "c"], out, err)
    assert code == 3
    assert out.getvalue() == "got 3\n"
    assert err.getvalue() == ""


def test_end_to_end_example_from_readme(tmp_path, monkeypatch):
    mod = _make_module(tmp_path, monkeypatch, "esh_greeter", '''
        def main(argv, out, err):
            out.write("hello " + " ".join(argv) + "\\n")
            return 0
    ''')
    out, err = io.StringIO(), io.StringIO()
    code = run_entry(f"{mod}:main", ["ada", "grace"], out, err)
    assert code == 0
    assert out.getvalue() == "hello ada grace\n"
    assert err.getvalue() == ""


def test_none_return_is_zero(tmp_path, monkeypatch):
    mod = _make_module(tmp_path, monkeypatch, "esh_none", '''
        def main(argv, out, err):
            out.write("did the work\\n")
            # no return -> None
    ''')
    out, err = io.StringIO(), io.StringIO()
    assert run_entry(f"{mod}:main", [], out, err) == 0
    assert out.getvalue() == "did the work\n"


def test_dotted_attribute_spec_resolves(tmp_path, monkeypatch):
    # The attr side can be dotted (Class.method), same as a real entry point.
    mod = _make_module(tmp_path, monkeypatch, "esh_dotted", '''
        class App:
            @staticmethod
            def run(argv, out, err):
                return 7
    ''')
    assert run_entry(f"{mod}:App.run", [], io.StringIO(), io.StringIO()) == 7


# --- edge cases the README does not enumerate ---

def test_systemexit_with_int_code(tmp_path, monkeypatch):
    # A callable may stop the program itself via sys.exit / SystemExit; the shim
    # must surface that code as the exit status, exactly like the terminal would.
    mod = _make_module(tmp_path, monkeypatch, "esh_exit3", '''
        def main(argv, out, err):
            raise SystemExit(3)
    ''')
    assert run_entry(f"{mod}:main", [], io.StringIO(), io.StringIO()) == 3


def test_systemexit_with_none_is_zero(tmp_path, monkeypatch):
    # `sys.exit()` with no argument -> SystemExit(None) -> status 0.
    mod = _make_module(tmp_path, monkeypatch, "esh_exitnone", '''
        def main(argv, out, err):
            raise SystemExit
    ''')
    assert run_entry(f"{mod}:main", [], io.StringIO(), io.StringIO()) == 0


def test_unresolvable_missing_module(tmp_path, monkeypatch):
    out, err = io.StringIO(), io.StringIO()
    code = run_entry("no_such_module_zzz:main", [], out, err)
    assert code == 1
    assert err.getvalue() != ""          # an error was reported
    assert out.getvalue() == ""          # nothing on stdout


def test_unresolvable_no_colon(tmp_path, monkeypatch):
    out, err = io.StringIO(), io.StringIO()
    code = run_entry("bogus_no_colon", [], out, err)
    assert code == 1
    assert err.getvalue() != ""


def test_unresolvable_missing_attribute(tmp_path, monkeypatch):
    mod = _make_module(tmp_path, monkeypatch, "esh_noattr", '''
        def main(argv, out, err):
            return 0
    ''')
    out, err = io.StringIO(), io.StringIO()
    code = run_entry(f"{mod}:does_not_exist", [], out, err)
    assert code == 1
    assert err.getvalue() != ""
