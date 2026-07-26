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
    options: list[str] = []
    positionals: list[str] = []
    end_of_options = False
    for arg in argv:
        if end_of_options:
            positionals.append(arg)
        elif arg == "--":
            end_of_options = True
        elif arg == "-":
            positionals.append(arg)
        elif arg.startswith("-"):
            options.append(arg)
        else:
            positionals.append(arg)
    return {"options": options, "positionals": positionals}



