"""checkrun — a CI-style check wrapper that obeys the shell's exit-code contract.

Reader: implement `checkrun` so test_checkrun.py passes. See README.md for the
scenario and the one worked example. Figuring out the full contract is the exercise.
"""
from __future__ import annotations

from typing import TextIO


def checkrun(argv: list[str], stdout: TextIO, stderr: TextIO) -> int:
    """Run the check described by ARGV and return a process exit code.

    ``argv`` is what ``sys.argv[1:]`` would be. Write any output to the ``stdout``
    / ``stderr`` streams passed in (do NOT touch ``sys.stdout`` directly) and
    return the exit code as an int. See README.md.
    """
    raise NotImplementedError("implement me — see README.md")
