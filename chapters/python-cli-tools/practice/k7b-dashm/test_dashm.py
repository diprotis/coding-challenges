"""Judge for k7b-dashm. Run: python3 -m pytest k7b-dashm"""
from __future__ import annotations

from dashm import dunder_main_source


def test_default_is_exact_standard_body():
    assert dunder_main_source() == "from .cli import main\n\nraise SystemExit(main())\n"


def test_default_has_import_line():
    assert "from .cli import main" in dunder_main_source()


def test_default_has_systemexit_line():
    assert "raise SystemExit(main())" in dunder_main_source()


def test_parameterised_entry_func():
    src = dunder_main_source("run")
    assert "from .cli import run" in src
    assert "raise SystemExit(run())" in src


def test_output_is_valid_python():
    # It's going into a real file, so it must actually compile.
    compile(dunder_main_source(), "<generated>", "exec")
    compile(dunder_main_source("app"), "<generated>", "exec")


def test_ends_with_trailing_newline():
    assert dunder_main_source().endswith("\n")
