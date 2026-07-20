"""jsonpp — pretty-print or compact JSON from a file or stdin (a mini `jq .`).

Reader: implement `jsonpp` so test_jsonpp.py passes. See README.md.
"""
from __future__ import annotations


def jsonpp(argv: list[str], stdin, stdout, stderr) -> int:
    """Reformat JSON read from FILE (or `stdin`) onto `stdout`.

    Return 0 on success; 1 on invalid input (message to `stderr`); 2 (via
    SystemExit) on a bad command line. See README.md.
    """
    raise NotImplementedError("implement me — see README.md")
