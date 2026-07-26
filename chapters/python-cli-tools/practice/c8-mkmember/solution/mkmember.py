"""mkmember — scaffold a uv workspace member + wire the root pyproject.

Reference solution. Standard library only (tomllib to read; text templates to write).
"""
from __future__ import annotations

import tomllib
from pathlib import Path

# --- templates for the member's files ---------------------------------------

MEMBER_PYPROJECT = """\
[project]
name = "{dist}"
version = "0.1.0"
requires-python = ">=3.12"
dependencies = []

[project.scripts]
{cmd} = "{dist}.cli:main"

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[tool.hatch.build.targets.wheel]
packages = ["src/{dist}"]
"""

INIT_STUB = '"""The {dist} package."""\n'

CLI_STUB = '''\
"""{dist}.cli — console-script entry point for the `{cmd}` command."""
from __future__ import annotations


def main() -> None:
    """Run the {cmd} tool. Reader: replace this stub with the real implementation."""
    raise NotImplementedError("implement me")
'''


def _patch_root(root_text: str, dist_name: str) -> str:
    """Add DIST_NAME to [project].dependencies and [tool.uv.sources], idempotently.

    We parse with tomllib only to *decide* whether the entries already exist, then
    edit the raw text so every other line (members, dep-groups, pytest config,
    existing sources) is preserved byte-for-byte.
    """
    data = tomllib.loads(root_text)
    deps = data.get("project", {}).get("dependencies", [])
    sources = data.get("tool", {}).get("uv", {}).get("sources", {})
    lines = root_text.splitlines(keepends=True)

    # 1. Insert a dependency element just before the array's closing "]".
    if dist_name not in deps:
        out, in_deps, done = [], False, False
        for ln in lines:
            s = ln.strip()
            if not done and s.startswith("dependencies") and s.endswith("["):
                in_deps = True
            elif in_deps and s == "]":
                out.append(f'    "{dist_name}",\n')
                in_deps = False          # stop: do NOT touch later arrays
                done = True
            out.append(ln)
        lines = out

    # 2. Insert the source mapping right after the [tool.uv.sources] header.
    if dist_name not in sources:
        out, done = [], False
        for ln in lines:
            out.append(ln)
            if not done and ln.strip() == "[tool.uv.sources]":
                out.append(f"{dist_name} = {{ workspace = true }}\n")
                done = True
        lines = out

    return "".join(lines)


def mkmember(root: str, slug: str, dist_name: str, command: str) -> dict:
    """Scaffold a new workspace member under ROOT and wire it into the root pyproject."""
    root_p = Path(root)
    member = root_p / "challenges" / slug
    src_pkg = member / "src" / dist_name
    src_pkg.mkdir(parents=True, exist_ok=True)     # re-runnable: no error if exists
    tests_dir = member / "tests"
    tests_dir.mkdir(parents=True, exist_ok=True)

    created: dict[str, str] = {}

    member_pp = member / "pyproject.toml"
    member_pp.write_text(
        MEMBER_PYPROJECT.format(dist=dist_name, cmd=command), encoding="utf-8"
    )
    created["member_pyproject"] = str(member_pp)

    init = src_pkg / "__init__.py"
    init.write_text(INIT_STUB.format(dist=dist_name), encoding="utf-8")
    created["init"] = str(init)

    cli = src_pkg / "cli.py"
    cli.write_text(CLI_STUB.format(dist=dist_name, cmd=command), encoding="utf-8")
    created["cli"] = str(cli)

    created["tests_dir"] = str(tests_dir)

    root_pp = root_p / "pyproject.toml"
    root_pp.write_text(
        _patch_root(root_pp.read_text(encoding="utf-8"), dist_name), encoding="utf-8"
    )
    created["root_pyproject"] = str(root_pp)

    return created
