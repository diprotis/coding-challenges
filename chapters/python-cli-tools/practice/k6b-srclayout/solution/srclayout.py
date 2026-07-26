"""srclayout — a pre-build linter for the src/ layout. Reference solution."""
from __future__ import annotations

from pathlib import Path


def _is_package(d: Path) -> bool:
    """A directory is an (importable) package if it holds an __init__.py."""
    return d.is_dir() and (d / "__init__.py").is_file()


def check_src_layout(root: str) -> list[str]:
    """Return a SORTED list of layout problems (empty list == OK)."""
    base = Path(root)
    problems: list[str] = []

    if not (base / "pyproject.toml").is_file():
        problems.append("missing pyproject.toml")

    src = base / "src"
    if not src.is_dir():
        problems.append("missing src/ directory")
    else:
        # src/ exists — is there at least one package inside it?
        if not any(_is_package(child) for child in src.iterdir()):
            problems.append("no package under src/ (need src/<pkg>/__init__.py)")

    # Any package sitting directly in the root (other than src/) is the
    # flat-layout mistake we're migrating away from.
    for child in base.iterdir():
        if child.name == "src":
            continue
        if _is_package(child):
            problems.append(
                f"package '{child.name}' at repo root should be under src/"
            )

    return sorted(problems)
