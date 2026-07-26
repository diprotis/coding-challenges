"""packagetaskcli — package a tiny taskcli as a uv workspace member. Reference solution.

Standard library only. This writes the *files* that make taskcli installable; the
acceptance suite resolves the entry point in-process to prove it wires up.
"""
from __future__ import annotations

from pathlib import Path

# --- the working tool: a minimal but real main(argv) -> int -----------------
# Persists tasks to a JSON list at --store, so `list` after `add` sees them.
CLI_SOURCE = '''\
"""taskcli.cli — a tiny task manager. `main(argv) -> int` for add/list."""
from __future__ import annotations

import argparse
import json
from pathlib import Path


def _load(store: Path) -> list[str]:
    if store.exists():
        return json.loads(store.read_text(encoding="utf-8"))
    return []


def _save(store: Path, tasks: list[str]) -> None:
    store.write_text(json.dumps(tasks), encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="taskcli", description="A tiny task manager.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_add = sub.add_parser("add", help="add a task")
    p_add.add_argument("text", help="the task description")
    p_add.add_argument("--store", required=True, help="path to the task store (JSON)")

    p_list = sub.add_parser("list", help="list tasks")
    p_list.add_argument("--store", required=True, help="path to the task store (JSON)")

    args = parser.parse_args(argv)
    store = Path(args.store)

    if args.cmd == "add":
        tasks = _load(store)
        tasks.append(args.text)
        _save(store, tasks)
        return 0

    if args.cmd == "list":
        for i, task in enumerate(_load(store), start=1):
            print(f"{i}. {task}")
        return 0

    return 2  # unreachable: argparse requires a subcommand
'''

INIT_SOURCE = '"""The taskcli package."""\n'

MEMBER_PYPROJECT = """\
[project]
name = "taskcli"
version = "0.1.0"
description = "A tiny task manager, packaged as a workspace member."
requires-python = ">=3.12"
dependencies = []

[project.scripts]
taskcli = "taskcli.cli:main"

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[tool.hatch.build.targets.wheel]
packages = ["src/taskcli"]
"""

ROOT_PYPROJECT = """\
[project]
name = "taskcli-workspace"
version = "0.1.0"
description = "Workspace root hosting the taskcli member."
requires-python = ">=3.12"
dependencies = [
    "taskcli",
]

[tool.uv]
package = false

[tool.uv.workspace]
members = ["pkgs/*"]

[tool.uv.sources]
taskcli = { workspace = true }

[dependency-groups]
dev = [
    "pytest>=8",
]
"""


def package_taskcli(root: str) -> dict:
    """Create a `taskcli` workspace member (src layout + pyproject) and a root
    workspace pyproject under ROOT. Return a dict of created paths."""
    root_p = Path(root)
    member = root_p / "pkgs" / "taskcli"
    src_pkg = member / "src" / "taskcli"
    src_pkg.mkdir(parents=True, exist_ok=True)
    (member / "tests").mkdir(parents=True, exist_ok=True)

    created: dict[str, str] = {}

    init = src_pkg / "__init__.py"
    init.write_text(INIT_SOURCE, encoding="utf-8")
    created["init"] = str(init)

    cli = src_pkg / "cli.py"
    cli.write_text(CLI_SOURCE, encoding="utf-8")
    created["cli"] = str(cli)

    member_pp = member / "pyproject.toml"
    member_pp.write_text(MEMBER_PYPROJECT, encoding="utf-8")
    created["member_pyproject"] = str(member_pp)

    root_pp = root_p / "pyproject.toml"
    root_pp.write_text(ROOT_PYPROJECT, encoding="utf-8")
    created["root_pyproject"] = str(root_pp)

    created["member_dir"] = str(member)
    return created
