"""Judge for k7a-resolveentry. Run: python3 -m pytest k7a-resolveentry

All targets are stdlib names, so the judge is deterministic and offline.
"""
from __future__ import annotations

import json
import os.path

import pytest

from resolveentry import resolve_entry


def test_resolves_os_path_join_is_real_function():
    fn = resolve_entry("os.path:join")
    assert fn is os.path.join          # the real object, not a copy
    assert fn("a", "b") == os.path.join("a", "b")


def test_resolves_json_dumps_and_calls():
    fn = resolve_entry("json:dumps")
    assert fn is json.dumps
    assert fn({"a": 1}) == '{"a": 1}'


def test_dotted_attribute_path_walks():
    # 'OrderedDict.fromkeys' is two getattr steps, not one.
    # (Bound classmethods aren't identity-stable, so verify by CALLING it.)
    fn = resolve_entry("collections:OrderedDict.fromkeys")
    assert dict(fn(["x", "y"])) == {"x": None, "y": None}


def test_no_colon_raises_valueerror():
    with pytest.raises(ValueError):
        resolve_entry("os.path")


def test_missing_module_propagates_importerror():
    # The launcher must SEE this error, not swallow it. ModuleNotFoundError is
    # a subclass of ImportError.
    with pytest.raises(ImportError):
        resolve_entry("totally_not_a_real_module_zzz:thing")


def test_returns_a_callable():
    assert callable(resolve_entry("json:loads"))
