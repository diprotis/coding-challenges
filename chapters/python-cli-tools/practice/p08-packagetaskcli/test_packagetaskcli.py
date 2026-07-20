"""Acceptance suite for p08-packagetaskcli. Run: python3 -m pytest p08-packagetaskcli

Builds the member+root under tmp_path, then resolves the console-script entry
point "taskcli.cli:main" the way a real launcher does (phase 7): add the member's
src to sys.path, import the module, getattr the function, call it. Offline and
deterministic; cleans up sys.path / sys.modules so repeated collection is safe.
"""
from __future__ import annotations

import importlib
import json
import sys
import tomllib
from pathlib import Path

import pytest

from packagetaskcli import package_taskcli


@pytest.fixture()
def built(tmp_path):
    """Run package_taskcli under a fresh tmp root; yield (root, created_paths)."""
    paths = package_taskcli(str(tmp_path))
    return tmp_path, paths


def _member_src(root: Path) -> Path:
    return root / "pkgs" / "taskcli" / "src"


def _resolve_main(root: Path, spec: str):
    """Resolve a 'module:func' entry-point spec from the member's src dir.

    Mirrors phase 7: split on ':', put src on sys.path, import, getattr. Cleans up
    afterward so the freshly-built tmp module never leaks between tests.
    """
    mod_name, _, attr = spec.partition(":")
    src = str(_member_src(root))
    # Snapshot any pre-existing taskcli* modules so a full-ladder run (where a
    # sibling item may also use a `taskcli` module) is left exactly as we found it.
    saved = {m: sys.modules[m] for m in list(sys.modules)
             if m == "taskcli" or m.startswith("taskcli.")}
    for name in saved:
        del sys.modules[name]
    sys.path.insert(0, src)
    try:
        mod = importlib.import_module(mod_name)
        return getattr(mod, attr)
    finally:
        if src in sys.path:
            sys.path.remove(src)
        # Remove OUR tmp build and restore whatever was there before.
        for name in [m for m in list(sys.modules)
                     if m == "taskcli" or m.startswith("taskcli.")]:
            del sys.modules[name]
        sys.modules.update(saved)


# --- milestone 1: member tree + valid pyproject -----------------------------

def test_member_files_exist(built):
    root, paths = built
    assert isinstance(paths, dict) and paths
    for role, p in paths.items():
        assert Path(p).exists(), f"{role} -> {p} missing"
    member = root / "pkgs" / "taskcli"
    assert (member / "src" / "taskcli" / "__init__.py").exists()
    assert (member / "src" / "taskcli" / "cli.py").exists()
    assert (member / "pyproject.toml").exists()


def test_member_pyproject_maps_the_console_script(built):
    root, _ = built
    mp = tomllib.loads(
        (root / "pkgs/taskcli/pyproject.toml").read_text(encoding="utf-8")
    )
    assert mp["project"]["name"] == "taskcli"
    assert mp["project"]["scripts"]["taskcli"] == "taskcli.cli:main"
    assert mp["build-system"]["build-backend"] == "hatchling.build"
    assert mp["tool"]["hatch"]["build"]["targets"]["wheel"]["packages"] == ["src/taskcli"]


# --- milestone 2: root workspace config valid -------------------------------

def test_root_workspace_config(built):
    root, _ = built
    rp = tomllib.loads((root / "pyproject.toml").read_text(encoding="utf-8"))
    assert rp["tool"]["uv"]["workspace"]["members"] == ["pkgs/*"]
    assert rp["tool"]["uv"]["package"] is False
    assert rp["tool"]["uv"]["sources"]["taskcli"] == {"workspace": True}
    assert "taskcli" in rp["project"]["dependencies"]


# --- milestone 3: the entry point resolves and runs -------------------------

def test_entry_point_resolves_and_add_then_list_work(built, tmp_path):
    root, _ = built
    spec = tomllib.loads(
        (root / "pkgs/taskcli/pyproject.toml").read_text(encoding="utf-8")
    )["project"]["scripts"]["taskcli"]
    main = _resolve_main(root, spec)

    store = tmp_path / "tasks.json"
    assert main(["add", "buy milk", "--store", str(store)]) == 0
    assert main(["list", "--store", str(store)]) == 0


def test_add_persists_and_list_shows_it(built, tmp_path, capsys):
    root, _ = built
    main = _resolve_main(root, "taskcli.cli:main")
    store = tmp_path / "tasks.json"

    main(["add", "buy milk", "--store", str(store)])
    capsys.readouterr()  # clear the add's output, if any
    rc = main(["list", "--store", str(store)])
    out = capsys.readouterr().out

    assert rc == 0
    assert "buy milk" in out            # the stored task is shown by `list`


def test_two_adds_accumulate(built, tmp_path, capsys):
    root, _ = built
    main = _resolve_main(root, "taskcli.cli:main")
    store = tmp_path / "tasks.json"

    main(["add", "first", "--store", str(store)])
    main(["add", "second", "--store", str(store)])
    capsys.readouterr()
    main(["list", "--store", str(store)])
    out = capsys.readouterr().out

    assert "first" in out and "second" in out


def test_store_is_created_and_holds_the_task(built, tmp_path):
    # The --store file must exist after an add and contain the task text.
    root, _ = built
    main = _resolve_main(root, "taskcli.cli:main")
    store = tmp_path / "sub" / "tasks.json"
    store.parent.mkdir()

    assert main(["add", "ship it", "--store", str(store)]) == 0
    assert store.exists()
    assert "ship it" in store.read_text(encoding="utf-8")


def test_list_on_empty_store_is_ok(built, tmp_path):
    # A list before any add must not crash; empty is a valid state, returns 0.
    root, _ = built
    main = _resolve_main(root, "taskcli.cli:main")
    store = tmp_path / "empty.json"
    assert main(["list", "--store", str(store)]) == 0
