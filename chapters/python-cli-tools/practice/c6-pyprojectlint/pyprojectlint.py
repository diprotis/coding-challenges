"""pyprojectlint — a pre-publish CI gate for pyproject.toml.

Reader: implement `pyprojectlint` so test_pyprojectlint.py passes.
See README.md for the scenario and the required (exit_code, messages) contract.
"""
from __future__ import annotations


def pyprojectlint(root: str) -> tuple[int, list[str]]:
    """Lint root/pyproject.toml. Return (exit_code, messages).

    exit_code is 0 iff the project is fit to ship (messages empty), else 1.
    See README.md.
    """
    raise NotImplementedError("implement me — see README.md")
