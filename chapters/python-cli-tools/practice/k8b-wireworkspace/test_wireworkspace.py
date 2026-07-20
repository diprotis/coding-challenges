"""Judge for k8b-wireworkspace. Run: python3 -m pytest k8b-wireworkspace

Parses the emitted TOML with tomllib (stdlib, Python 3.11+). Offline, deterministic.
"""
from __future__ import annotations

import tomllib

from wireworkspace import wire_member


def _parse(dist, members):
    return tomllib.loads(wire_member(dist, members))


def test_output_is_a_string():
    assert isinstance(wire_member("ccwc", ["challenges/*"]), str)


def test_output_parses_as_toml():
    # Must not raise.
    _parse("ccwc", ["challenges/*"])


def test_source_is_workspace_true():
    data = _parse("ccwc", ["challenges/*"])
    assert data["tool"]["uv"]["sources"]["ccwc"] == {"workspace": True}


def test_dist_in_dependencies():
    data = _parse("ccwc", ["challenges/*"])
    assert "ccwc" in data["project"]["dependencies"]


def test_members_present_single():
    data = _parse("ccwc", ["challenges/*"])
    assert data["tool"]["uv"]["workspace"]["members"] == ["challenges/*"]


def test_root_is_not_a_package():
    data = _parse("ccwc", ["challenges/*"])
    assert data["tool"]["uv"]["package"] is False


def test_members_are_sorted_and_preserved():
    data = _parse("newpkg", ["pkgs/*", "challenges/*", "apps/*"])
    assert data["tool"]["uv"]["workspace"]["members"] == [
        "apps/*", "challenges/*", "pkgs/*",
    ]


def test_second_dist_wires_correctly():
    data = _parse("newpkg", ["pkgs/*", "challenges/*", "apps/*"])
    assert data["tool"]["uv"]["sources"]["newpkg"] == {"workspace": True}
    assert "newpkg" in data["project"]["dependencies"]


# --- edges the README implies -----------------------------------------------

def test_empty_members_list():
    data = _parse("solo", [])
    assert data["tool"]["uv"]["workspace"]["members"] == []
    assert data["tool"]["uv"]["sources"]["solo"] == {"workspace": True}
    assert "solo" in data["project"]["dependencies"]


def test_hyphenated_dist_name_is_valid():
    # A distribution name may contain hyphens; must remain a valid TOML key.
    data = _parse("cc-json", ["challenges/*"])
    assert data["tool"]["uv"]["sources"]["cc-json"] == {"workspace": True}
    assert "cc-json" in data["project"]["dependencies"]


def test_already_sorted_members_unchanged():
    data = _parse("x", ["a/*", "b/*"])
    assert data["tool"]["uv"]["workspace"]["members"] == ["a/*", "b/*"]
