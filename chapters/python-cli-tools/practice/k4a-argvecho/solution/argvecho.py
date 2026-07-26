"""Reference implementation of argvecho.parse_argv. Passes test_argvecho.py."""
from __future__ import annotations


def parse_argv(argv: list[str]) -> dict:
    options: list[str] = []
    positionals: list[str] = []
    end_of_options = False  # flipped True once we've seen a bare "--"

    for tok in argv:
        if end_of_options:
            # Past the marker: everything is a positional, flaggy or not.
            positionals.append(tok)
        elif tok == "--":
            # The marker itself is consumed, not stored.
            end_of_options = True
        elif tok == "-":
            # Bare dash = "use stdin"; it's a positional by convention.
            positionals.append(tok)
        elif tok.startswith("-"):
            options.append(tok)
        else:
            positionals.append(tok)

    return {"options": options, "positionals": positionals}
