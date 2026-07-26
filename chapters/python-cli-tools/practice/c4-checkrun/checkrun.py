"""checkrun — a CI-style check wrapper that obeys the shell's exit-code contract.

Reader: implement `checkrun` so test_checkrun.py passes. See README.md for the
scenario and the one worked example. Figuring out the full contract is the exercise.
"""
from __future__ import annotations

from typing import TextIO


USAGE = "usage: checkrun [-q] NAME"


def checkrun(argv: list[str], stdout: TextIO, stderr: TextIO) -> int:
    """Run the check described by ARGV and return a process exit code.

    ``argv`` is what ``sys.argv[1:]`` would be. Write any output to the ``stdout``
    / ``stderr`` streams passed in (do NOT touch ``sys.stdout`` directly) and
    return the exit code as an int. See README.md.
    """
    quiet: bool = False
    names: list[str] = []

    for arg in argv:
        if arg == "-q":
            quiet = True
        elif arg.startswith("-") and arg != "-":
            print(USAGE, file=stderr)
            return 2
        else:
            names.append(arg)

    # check for 1 word
    if len(names) != 1:
        print(USAGE, file=stderr)
        return 2

    # check for the word
    name = names[0]
    if len(name) % 2 == 0:
        if not quiet:
            print(f"PASS: {name}", file=stdout)
        return 0

    # failure is always bad
    print(f"FAIL: {name}", file=stderr)
    return 1


