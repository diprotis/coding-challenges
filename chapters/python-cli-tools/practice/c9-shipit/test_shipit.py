"""Judge for c9-shipit. Run: python3 -m pytest c9-shipit

Offline and deterministic: builds a real package under tmp_path, ships it both
ways, and checks the artifacts are genuinely runnable. The unknown-audience case
is NOT enumerated in the README's example — a challenge judge probes the corner
the brief only implies ("figure out what to do for an audience you don't
recognise").
"""
from __future__ import annotations

import os
import subprocess
import sys
import zipfile

import pytest

from shipit import shipit


def _make_pkg(tmp_path, name="taskcli", printed="taskcli ran"):
    """Create source_dir/<name>/{__init__,cli}.py and return that package dir."""
    src = tmp_path / name
    src.mkdir()
    (src / "__init__.py").write_text("", encoding="utf-8")
    (src / "cli.py").write_text(
        f"def main():\n    print({printed!r})\n    return 0\n", encoding="utf-8"
    )
    return src


# --- pyz audience --------------------------------------------------------

def test_pyz_returns_zipapp_kind_and_path(tmp_path):
    src = _make_pkg(tmp_path)
    out = tmp_path / "dist"
    result = shipit(str(src), "cli:main", "pyz", str(out))
    assert result["kind"] == "zipapp"
    assert result["path"].endswith("taskcli.pyz")


def test_pyz_file_is_a_valid_zip_with_main(tmp_path):
    src = _make_pkg(tmp_path)
    out = tmp_path / "dist"
    result = shipit(str(src), "cli:main", "pyz", str(out))
    path = result["path"]
    assert os.path.exists(path)
    assert zipfile.is_zipfile(path)
    with zipfile.ZipFile(path) as z:
        assert "__main__.py" in z.namelist()


def test_pyz_actually_runs(tmp_path):
    src = _make_pkg(tmp_path, printed="hello-pyz")
    out = tmp_path / "dist"
    result = shipit(str(src), "cli:main", "pyz", str(out))
    proc = subprocess.run(
        [sys.executable, result["path"]], capture_output=True, text=True, timeout=30
    )
    assert proc.returncode == 0
    assert "hello-pyz" in proc.stdout


def test_pyz_creates_out_dir_if_missing(tmp_path):
    src = _make_pkg(tmp_path)
    out = tmp_path / "does" / "not" / "exist"
    result = shipit(str(src), "cli:main", "pyz", str(out))
    assert os.path.exists(result["path"])


# --- module audience -----------------------------------------------------

def test_module_returns_runcmd(tmp_path):
    src = _make_pkg(tmp_path)
    out = tmp_path / "dist"
    result = shipit(str(src), "cli:main", "module", str(out))
    assert result["kind"] == "module"
    assert result["runcmd"] == "python -m taskcli"


def test_module_creates_main_py(tmp_path):
    src = _make_pkg(tmp_path)
    out = tmp_path / "dist"
    shipit(str(src), "cli:main", "module", str(out))
    assert (src / "__main__.py").exists()


def test_module_dash_m_actually_runs(tmp_path):
    # The generated __main__.py must make `python -m taskcli` invoke main().
    src = _make_pkg(tmp_path, printed="hello-module")
    out = tmp_path / "dist"
    shipit(str(src), "cli:main", "module", str(out))
    proc = subprocess.run(
        [sys.executable, "-m", "taskcli"],
        capture_output=True, text=True, cwd=str(tmp_path), timeout=30,
    )
    assert proc.returncode == 0
    assert "hello-module" in proc.stdout


def test_module_does_not_clobber_existing_main(tmp_path):
    # HIDDEN edge: if a __main__.py already exists, leave it alone.
    src = _make_pkg(tmp_path)
    (src / "__main__.py").write_text(
        "print('CUSTOM'); raise SystemExit(0)\n", encoding="utf-8"
    )
    out = tmp_path / "dist"
    shipit(str(src), "cli:main", "module", str(out))
    assert "CUSTOM" in (src / "__main__.py").read_text(encoding="utf-8")


# --- unknown audience (NOT in the README example) ------------------------

def test_unknown_audience_raises_value_error(tmp_path):
    src = _make_pkg(tmp_path)
    out = tmp_path / "dist"
    with pytest.raises(ValueError):
        shipit(str(src), "cli:main", "docker", str(out))
