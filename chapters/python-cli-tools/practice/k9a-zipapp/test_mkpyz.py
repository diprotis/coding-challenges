"""Judge for k9a-zipapp. Run: python3 -m pytest k9a-zipapp

Fully offline and deterministic: builds a tiny package under tmp_path, bundles it
into a .pyz, and asserts the archive is real (valid zip + generated __main__.py).
Running the .pyz in a subprocess is an optional extra check, kept robust.
"""
from __future__ import annotations

import subprocess
import sys
import zipfile

from mkpyz import make_pyz


def _make_pkg(tmp_path, printed="hi"):
    """Create a minimal source dir with a cli.py exposing main()."""
    src = tmp_path / "greetpkg"
    src.mkdir()
    (src / "__init__.py").write_text("", encoding="utf-8")
    (src / "cli.py").write_text(
        f"def main():\n    print({printed!r})\n    return 0\n", encoding="utf-8"
    )
    return src


def test_returns_the_target_path(tmp_path):
    src = _make_pkg(tmp_path)
    target = str(tmp_path / "tool.pyz")
    result = make_pyz(str(src), "cli:main", target)
    assert result == target


def test_target_file_exists(tmp_path):
    src = _make_pkg(tmp_path)
    target = str(tmp_path / "tool.pyz")
    make_pyz(str(src), "cli:main", target)
    assert (tmp_path / "tool.pyz").exists()


def test_target_is_a_valid_zip(tmp_path):
    src = _make_pkg(tmp_path)
    target = str(tmp_path / "tool.pyz")
    make_pyz(str(src), "cli:main", target)
    assert zipfile.is_zipfile(target)


def test_archive_contains_generated_main(tmp_path):
    # zipapp writes a __main__.py from the `main` spec — the reader never does.
    src = _make_pkg(tmp_path)
    target = str(tmp_path / "tool.pyz")
    make_pyz(str(src), "cli:main", target)
    with zipfile.ZipFile(target) as z:
        names = z.namelist()
    assert "__main__.py" in names


def test_archive_contains_the_source_modules(tmp_path):
    src = _make_pkg(tmp_path)
    target = str(tmp_path / "tool.pyz")
    make_pyz(str(src), "cli:main", target)
    with zipfile.ZipFile(target) as z:
        names = z.namelist()
    assert "cli.py" in names  # our module travelled into the archive


def test_pyz_actually_runs(tmp_path):
    # Extra assurance: the produced artifact runs and prints via the entry point.
    src = _make_pkg(tmp_path, printed="hello-from-pyz")
    target = str(tmp_path / "tool.pyz")
    make_pyz(str(src), "cli:main", target)
    proc = subprocess.run(
        [sys.executable, target], capture_output=True, text=True, timeout=30
    )
    assert proc.returncode == 0
    assert "hello-from-pyz" in proc.stdout
