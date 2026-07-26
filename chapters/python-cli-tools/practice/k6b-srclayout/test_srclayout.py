"""Judge for k6b-srclayout. Run: python3 -m pytest k6b-srclayout

Builds real project trees under tmp_path and asserts the exact problem strings.
No network, no disk outside tmp_path.
"""
from __future__ import annotations

from srclayout import check_src_layout

MISSING_PYPROJECT = "missing pyproject.toml"
MISSING_SRC = "missing src/ directory"
NO_PKG_UNDER_SRC = "no package under src/ (need src/<pkg>/__init__.py)"


def _pkg_at_root(name: str) -> str:
    return f"package '{name}' at repo root should be under src/"


def _make_pyproject(root):
    (root / "pyproject.toml").write_text('[project]\nname = "x"\n', encoding="utf-8")


def _make_pkg(parent, name):
    pkg = parent / name
    pkg.mkdir(parents=True)
    (pkg / "__init__.py").write_text("", encoding="utf-8")
    return pkg


def test_correct_src_layout_is_clean(tmp_path):
    _make_pyproject(tmp_path)
    _make_pkg(tmp_path / "src", "mypkg")
    assert check_src_layout(str(tmp_path)) == []


def test_missing_pyproject(tmp_path):
    _make_pkg(tmp_path / "src", "mypkg")
    assert check_src_layout(str(tmp_path)) == [MISSING_PYPROJECT]


def test_missing_src(tmp_path):
    _make_pyproject(tmp_path)
    result = check_src_layout(str(tmp_path))
    assert MISSING_SRC in result
    # When src/ is absent we don't ALSO nag about no package under it.
    assert NO_PKG_UNDER_SRC not in result


def test_empty_src_has_no_package(tmp_path):
    _make_pyproject(tmp_path)
    (tmp_path / "src").mkdir()
    assert check_src_layout(str(tmp_path)) == [NO_PKG_UNDER_SRC]


def test_package_at_root_flagged(tmp_path):
    _make_pyproject(tmp_path)
    _make_pkg(tmp_path / "src", "mypkg")   # correct package present
    _make_pkg(tmp_path, "legacy")          # stray package at root
    assert check_src_layout(str(tmp_path)) == [_pkg_at_root("legacy")]


def test_tests_dir_not_flagged(tmp_path):
    # tests/ with no __init__.py is not a package; must not be reported.
    _make_pyproject(tmp_path)
    _make_pkg(tmp_path / "src", "mypkg")
    tests = tmp_path / "tests"
    tests.mkdir()
    (tests / "test_thing.py").write_text("", encoding="utf-8")
    assert check_src_layout(str(tmp_path)) == []


def test_result_is_sorted(tmp_path):
    # Multiple problems at once: missing pyproject + package at root, empty src.
    (tmp_path / "src").mkdir()
    _make_pkg(tmp_path, "legacy")
    result = check_src_layout(str(tmp_path))
    assert result == sorted(result)
    assert MISSING_PYPROJECT in result
    assert NO_PKG_UNDER_SRC in result
    assert _pkg_at_root("legacy") in result


def test_returns_list(tmp_path):
    _make_pyproject(tmp_path)
    _make_pkg(tmp_path / "src", "mypkg")
    assert isinstance(check_src_layout(str(tmp_path)), list)
