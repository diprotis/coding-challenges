"""packagetaskcli — turn a tiny taskcli into an installable uv workspace member.

Reader: implement `package_taskcli` so test_package_taskcli.py passes. You build
the *packaging* (member src layout + pyproject + root workspace pyproject) around
a working `main(argv=None) -> int`. See README.md for milestones and acceptance.
"""
from __future__ import annotations


def package_taskcli(root: str) -> dict:
    """Create a `taskcli` workspace member and a root workspace pyproject under ROOT.

    Under `root/pkgs/taskcli/`: a `src` layout package (`src/taskcli/__init__.py`,
    `src/taskcli/cli.py` with a working `main(argv=None) -> int` supporting
    `add`/`list` against a `--store` path), and a hatchling `pyproject.toml` with
    `[project.scripts] taskcli = "taskcli.cli:main"`. At `root/pyproject.toml`: a
    workspace root (`members = ["pkgs/*"]`, `package = false`, sources wiring).
    Return a dict of created paths. See README.md.
    """
    raise NotImplementedError("implement me — see README.md")
