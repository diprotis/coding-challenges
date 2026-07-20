"""Judge for c6-pyprojectlint. Run: python3 -m pytest c6-pyprojectlint

Builds project trees under tmp_path. We assert the CONTRACT (exit code, and that
the exit code agrees with whether messages were produced) — not the exact wording,
which the README leaves to the author. No network, no disk outside tmp_path.
"""
from __future__ import annotations

from pyprojectlint import pyprojectlint

# A fully-correct pyproject mirroring the real ccwc shape.
GOOD_TOML = """\
[project]
name = "ccwc"
version = "0.1.0"
description = "demo"
requires-python = ">=3.12"
dependencies = []

[project.scripts]
ccwc = "ccwc.cli:main"

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[tool.hatch.build.targets.wheel]
packages = ["src/ccwc"]
"""


def _write(root, toml_text):
    (root / "pyproject.toml").write_text(toml_text, encoding="utf-8")


def _make_src_pkg(root, name):
    pkg = root / "src" / name
    pkg.mkdir(parents=True)
    (pkg / "__init__.py").write_text("", encoding="utf-8")


def _assert_contract(result):
    """Every result must be a (int, list[str]) with code==0 iff messages empty."""
    code, msgs = result
    assert isinstance(code, int)
    assert isinstance(msgs, list) and all(isinstance(m, str) for m in msgs)
    assert (code == 0) == (len(msgs) == 0), "exit code must agree with messages"
    return code, msgs


def test_correct_project_passes(tmp_path):
    _write(tmp_path, GOOD_TOML)
    _make_src_pkg(tmp_path, "ccwc")
    result = pyprojectlint(str(tmp_path))
    assert result == (0, [])


def test_missing_version_fails(tmp_path):
    toml = GOOD_TOML.replace('version = "0.1.0"\n', "")
    _write(tmp_path, toml)
    _make_src_pkg(tmp_path, "ccwc")
    code, msgs = _assert_contract(pyprojectlint(str(tmp_path)))
    assert code == 1
    assert msgs  # at least one complaint


def test_missing_name_fails(tmp_path):
    toml = GOOD_TOML.replace('name = "ccwc"\n', "")
    _write(tmp_path, toml)
    _make_src_pkg(tmp_path, "ccwc")
    code, _ = _assert_contract(pyprojectlint(str(tmp_path)))
    assert code == 1


def test_missing_requires_python_fails(tmp_path):
    toml = GOOD_TOML.replace('requires-python = ">=3.12"\n', "")
    _write(tmp_path, toml)
    _make_src_pkg(tmp_path, "ccwc")
    code, _ = _assert_contract(pyprojectlint(str(tmp_path)))
    assert code == 1


def test_missing_build_system_fails(tmp_path):
    # Drop the whole [build-system] table (and the trailing [tool.hatch...]).
    toml = GOOD_TOML.split("[build-system]")[0]
    _write(tmp_path, toml)
    _make_src_pkg(tmp_path, "ccwc")
    code, _ = _assert_contract(pyprojectlint(str(tmp_path)))
    assert code == 1


def test_build_system_without_backend_fails(tmp_path):
    toml = GOOD_TOML.replace('build-backend = "hatchling.build"\n', "")
    _write(tmp_path, toml)
    _make_src_pkg(tmp_path, "ccwc")
    code, _ = _assert_contract(pyprojectlint(str(tmp_path)))
    assert code == 1


def test_script_points_at_missing_package_fails(tmp_path):
    # HIDDEN EDGE (not enumerated in the README examples): the [project.scripts]
    # target names package `ccwc`, but nothing is on disk for it. Install would
    # "succeed" and the command would then ModuleNotFoundError. The gate must catch it.
    _write(tmp_path, GOOD_TOML)
    # deliberately do NOT create src/ccwc/
    code, msgs = _assert_contract(pyprojectlint(str(tmp_path)))
    assert code == 1
    assert msgs


def test_script_resolves_under_flat_layout(tmp_path):
    # A package at the root (flat layout) should also satisfy the entry-point check.
    _write(tmp_path, GOOD_TOML)
    pkg = tmp_path / "ccwc"
    pkg.mkdir()
    (pkg / "__init__.py").write_text("", encoding="utf-8")
    result = pyprojectlint(str(tmp_path))
    assert result == (0, [])


def test_no_scripts_table_is_fine(tmp_path):
    # [project.scripts] is optional; a library with no console command is valid.
    toml = GOOD_TOML.replace('[project.scripts]\nccwc = "ccwc.cli:main"\n\n', "")
    _write(tmp_path, toml)
    result = pyprojectlint(str(tmp_path))
    assert result == (0, [])


def test_malformed_toml_fails(tmp_path):
    _write(tmp_path, "[project]\nname = \nthis is not valid toml ===")
    code, msgs = _assert_contract(pyprojectlint(str(tmp_path)))
    assert code == 1
    assert msgs


def test_missing_pyproject_fails(tmp_path):
    # Empty dir: no pyproject.toml at all.
    code, msgs = _assert_contract(pyprojectlint(str(tmp_path)))
    assert code == 1
    assert msgs
