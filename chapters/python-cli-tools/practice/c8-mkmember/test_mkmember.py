"""Judge for c8-mkmember. Run: python3 -m pytest c8-mkmember

Uses tmp_path for a real (throwaway) workspace root and tomllib to parse results.
Fully offline and deterministic. Some cases (idempotency, root preservation) are
NOT spelled out in the README — a challenge judge probes the corners.
"""
from __future__ import annotations

import tomllib
from pathlib import Path

from mkmember import mkmember

# A realistic workspace root, shaped like this repo's real pyproject.toml.
SEED_ROOT = """\
[project]
name = "coding-challenges"
version = "0.1.0"
description = "Workspace root for codingchallenges.fyi solutions"
requires-python = ">=3.12"
dependencies = [
    "ccwc",
]

[tool.uv]
package = false

[tool.uv.workspace]
members = ["challenges/*"]

[tool.uv.sources]
ccwc = { workspace = true }

[dependency-groups]
dev = [
    "pytest>=8",
]

[tool.pytest.ini_options]
testpaths = ["challenges"]
"""


def _seed(tmp_path: Path) -> Path:
    (tmp_path / "pyproject.toml").write_text(SEED_ROOT, encoding="utf-8")
    (tmp_path / "challenges").mkdir()
    return tmp_path


def test_returns_dict_of_existing_paths(tmp_path):
    _seed(tmp_path)
    paths = mkmember(str(tmp_path), "02-json", "ccjson", "ccjson")
    assert isinstance(paths, dict)
    assert paths, "expected a non-empty dict of created paths"
    for role, p in paths.items():
        assert Path(p).exists(), f"{role} -> {p} does not exist"


def test_member_dir_and_src_layout(tmp_path):
    _seed(tmp_path)
    mkmember(str(tmp_path), "02-json", "ccjson", "ccjson")
    member = tmp_path / "challenges" / "02-json"
    assert (member / "pyproject.toml").exists()
    assert (member / "src" / "ccjson" / "__init__.py").exists()
    assert (member / "src" / "ccjson" / "cli.py").exists()
    assert (member / "tests").is_dir()


def test_member_pyproject_parses_and_maps_the_script(tmp_path):
    _seed(tmp_path)
    mkmember(str(tmp_path), "02-json", "ccjson", "ccjson")
    mp = tomllib.loads(
        (tmp_path / "challenges/02-json/pyproject.toml").read_text(encoding="utf-8")
    )
    assert mp["project"]["name"] == "ccjson"
    assert mp["project"]["scripts"]["ccjson"] == "ccjson.cli:main"
    assert mp["build-system"]["build-backend"] == "hatchling.build"
    assert mp["tool"]["hatch"]["build"]["targets"]["wheel"]["packages"] == ["src/ccjson"]


def test_command_can_differ_from_dist_name(tmp_path):
    # The console-script name and the distribution name are independent.
    _seed(tmp_path)
    mkmember(str(tmp_path), "03-cut", "cccut", "cut-cols")
    mp = tomllib.loads(
        (tmp_path / "challenges/03-cut/pyproject.toml").read_text(encoding="utf-8")
    )
    assert mp["project"]["scripts"]["cut-cols"] == "cccut.cli:main"


def test_cli_stub_defines_main_and_raises(tmp_path):
    _seed(tmp_path)
    mkmember(str(tmp_path), "02-json", "ccjson", "ccjson")
    cli = (tmp_path / "challenges/02-json/src/ccjson/cli.py").read_text(encoding="utf-8")
    assert "def main() -> None" in cli
    assert "NotImplementedError" in cli


def test_root_now_sources_the_new_member_from_workspace(tmp_path):
    _seed(tmp_path)
    mkmember(str(tmp_path), "02-json", "ccjson", "ccjson")
    root = tomllib.loads((tmp_path / "pyproject.toml").read_text(encoding="utf-8"))
    assert root["tool"]["uv"]["sources"]["ccjson"] == {"workspace": True}
    assert "ccjson" in root["project"]["dependencies"]


# --- corners the README only implies ----------------------------------------

def test_root_preserves_existing_ccwc_wiring(tmp_path):
    # HIDDEN edge: patching must not disturb the pre-existing member.
    _seed(tmp_path)
    mkmember(str(tmp_path), "02-json", "ccjson", "ccjson")
    root = tomllib.loads((tmp_path / "pyproject.toml").read_text(encoding="utf-8"))
    assert root["tool"]["uv"]["sources"]["ccwc"] == {"workspace": True}
    assert "ccwc" in root["project"]["dependencies"]
    assert root["tool"]["uv"]["workspace"]["members"] == ["challenges/*"]


def test_root_preserves_dependency_groups_and_pytest_config(tmp_path):
    # HIDDEN edge: only [project].dependencies and [tool.uv.sources] change.
    _seed(tmp_path)
    mkmember(str(tmp_path), "02-json", "ccjson", "ccjson")
    root = tomllib.loads((tmp_path / "pyproject.toml").read_text(encoding="utf-8"))
    assert root["dependency-groups"]["dev"] == ["pytest>=8"]
    assert root["tool"]["pytest"]["ini_options"]["testpaths"] == ["challenges"]
    assert root["tool"]["uv"]["package"] is False


def test_root_stays_valid_toml(tmp_path):
    _seed(tmp_path)
    mkmember(str(tmp_path), "02-json", "ccjson", "ccjson")
    # Must not raise.
    tomllib.loads((tmp_path / "pyproject.toml").read_text(encoding="utf-8"))


def test_calling_twice_is_idempotent(tmp_path):
    # HIDDEN edge: re-running for an existing member must not corrupt the root
    # toml or duplicate the dependency / source entry.
    _seed(tmp_path)
    mkmember(str(tmp_path), "02-json", "ccjson", "ccjson")
    first = (tmp_path / "pyproject.toml").read_text(encoding="utf-8")
    mkmember(str(tmp_path), "02-json", "ccjson", "ccjson")  # again
    second = (tmp_path / "pyproject.toml").read_text(encoding="utf-8")

    root = tomllib.loads(second)
    assert root["project"]["dependencies"].count("ccjson") == 1
    assert list(root["tool"]["uv"]["sources"]).count("ccjson") == 1
    # and the member pyproject is still valid after a re-scaffold
    tomllib.loads(
        (tmp_path / "challenges/02-json/pyproject.toml").read_text(encoding="utf-8")
    )
    # a no-op re-run should leave the root file byte-identical
    assert first == second


def test_two_distinct_members_both_wired(tmp_path):
    _seed(tmp_path)
    mkmember(str(tmp_path), "02-json", "ccjson", "ccjson")
    mkmember(str(tmp_path), "03-b64", "ccbase64", "ccbase64")
    root = tomllib.loads((tmp_path / "pyproject.toml").read_text(encoding="utf-8"))
    assert root["tool"]["uv"]["sources"]["ccjson"] == {"workspace": True}
    assert root["tool"]["uv"]["sources"]["ccbase64"] == {"workspace": True}
    assert "ccjson" in root["project"]["dependencies"]
    assert "ccbase64" in root["project"]["dependencies"]
    # original member survives both patches
    assert "ccwc" in root["project"]["dependencies"]
