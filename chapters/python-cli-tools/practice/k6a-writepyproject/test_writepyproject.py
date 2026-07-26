"""Judge for k6a-writepyproject. Run: python3 -m pytest k6a-writepyproject

The reader returns a TOML *string*; we parse it with the stdlib `tomllib`
(Python 3.11+) and assert the structure the README promises. No disk, no network.
"""
from __future__ import annotations

import tomllib

from writepyproject import build_pyproject


def _parse(name, version, description, entry):
    text = build_pyproject(name, version, description, entry)
    assert isinstance(text, str), "build_pyproject must return a string"
    return tomllib.loads(text)


def test_hexpeek_project_metadata():
    data = _parse("hexpeek", "0.1.0", "Hex-dump the first N bytes of a file", "hexpeek.cli:main")
    assert data["project"]["name"] == "hexpeek"
    assert data["project"]["version"] == "0.1.0"
    assert data["project"]["description"] == "Hex-dump the first N bytes of a file"
    assert data["project"]["requires-python"] == ">=3.12"


def test_hexpeek_build_system():
    data = _parse("hexpeek", "0.1.0", "Hex-dump the first N bytes of a file", "hexpeek.cli:main")
    assert data["build-system"]["build-backend"] == "hatchling.build"
    assert "hatchling" in data["build-system"]["requires"]


def test_hexpeek_entry_point():
    data = _parse("hexpeek", "0.1.0", "Hex-dump the first N bytes of a file", "hexpeek.cli:main")
    assert data["project"]["scripts"]["hexpeek"] == "hexpeek.cli:main"


def test_shout_generalises():
    data = _parse("shout", "1.2.0", "Uppercase a stream", "shout.cli:main")
    assert data["project"]["name"] == "shout"
    assert data["project"]["version"] == "1.2.0"
    assert data["project"]["scripts"]["shout"] == "shout.cli:main"
    assert data["build-system"]["build-backend"] == "hatchling.build"


def test_script_key_matches_name():
    # The command key must equal `name`, whatever the name is.
    data = _parse("reencode", "0.3.1", "Convert a file between encodings", "reencode.cli:main")
    assert "reencode" in data["project"]["scripts"]
    assert data["project"]["scripts"]["reencode"] == "reencode.cli:main"


def test_output_is_valid_toml():
    # If tomllib can parse it without raising, the shape is well-formed.
    text = build_pyproject("hexpeek", "0.1.0", "Hex-dump the first N bytes of a file", "hexpeek.cli:main")
    tomllib.loads(text)  # would raise tomllib.TOMLDecodeError on malformed output
