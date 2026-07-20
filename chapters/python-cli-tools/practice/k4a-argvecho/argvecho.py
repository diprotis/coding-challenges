"""argvecho — report exactly how the shell split a command line.

Reader: implement `parse_argv` so test_argvecho.py passes. See README.md for the
options-vs-positionals rules, the `--` marker, and the bare-`-` convention.
"""
from __future__ import annotations


def parse_argv(argv: list[str]) -> dict:
    """Split ARGV (what ``sys.argv[1:]`` would be) into options and positionals.

    Return ``{"options": [...], "positionals": [...]}``. A token that starts with
    ``-`` is an option, EXCEPT the bare ``-`` (a positional, by stdin convention).
    A ``--`` token is the end-of-options marker: every token after it is a
    positional even if it starts with ``-``. See README.md for examples.
    """
    raise NotImplementedError("implement me — see README.md")
