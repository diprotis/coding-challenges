"""pyprojectlint — a pre-publish CI gate for pyproject.toml. Reference solution."""
from __future__ import annotations

import tomllib
from pathlib import Path


def _top_package(entry: str) -> str:
    """The importable top-level package named by a "pkg.module:func" target.

    "ccwc.cli:main"  -> "ccwc"
    "hexpeek:main"   -> "hexpeek"   (no module dots)
    "a.b.c:f"        -> "a"
    """
    module_path = entry.split(":", 1)[0]   # drop the :func part
    return module_path.split(".", 1)[0]    # first dotted component


def _package_on_disk(base: Path, pkg: str) -> bool:
    """True if package `pkg` exists under a src layout or a flat layout."""
    return (base / "src" / pkg).is_dir() or (base / pkg).is_dir()


def pyprojectlint(root: str) -> tuple[int, list[str]]:
    """Lint root/pyproject.toml. Return (exit_code, messages)."""
    base = Path(root)
    path = base / "pyproject.toml"
    messages: list[str] = []

    # 0. The file must exist and parse.
    if not path.is_file():
        return 1, ["missing pyproject.toml"]
    try:
        data = tomllib.loads(path.read_text(encoding="utf-8"))
    except tomllib.TOMLDecodeError as exc:
        return 1, [f"pyproject.toml is not valid TOML: {exc}"]

    # 1. [project] must declare the essentials.
    project = data.get("project", {})
    if not isinstance(project, dict):
        messages.append("[project] table is missing")
        project = {}
    for field in ("name", "version", "requires-python"):
        if field not in project:
            messages.append(f"[project] is missing required field '{field}'")

    # 2. [build-system] must name a build-backend.
    build_system = data.get("build-system")
    if not isinstance(build_system, dict):
        messages.append("[build-system] table is missing")
    elif "build-backend" not in build_system:
        messages.append("[build-system] is missing 'build-backend'")

    # 3. Each declared console script must resolve to a package on disk.
    scripts = project.get("scripts", {})
    if isinstance(scripts, dict):
        for command, target in scripts.items():
            if not isinstance(target, str) or ":" not in target:
                messages.append(
                    f"script '{command}' has a malformed target '{target}' "
                    "(want 'pkg.module:func')"
                )
                continue
            pkg = _top_package(target)
            if not _package_on_disk(base, pkg):
                messages.append(
                    f"script '{command}' points at package '{pkg}', "
                    f"but no src/{pkg}/ or {pkg}/ exists on disk"
                )

    return (0, []) if not messages else (1, messages)
