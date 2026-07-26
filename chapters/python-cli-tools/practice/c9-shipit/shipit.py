"""shipit — a release helper that builds the right artifact for an audience.

Reader: implement `shipit` so test_shipit.py passes. See README.md for the brief.
"""
from __future__ import annotations


def shipit(source_dir: str, entry: str, audience: str, out_dir: str) -> dict:
    """Produce a distribution artifact for AUDIENCE; return a dict describing it.

    - audience="pyz":    build a zipapp at out_dir/<pkg>.pyz.
    - audience="module": ensure source has a __main__.py; report the run command.
    See README.md for the scenario, return shapes, and constraints.
    """
    raise NotImplementedError("implement me — see README.md")
