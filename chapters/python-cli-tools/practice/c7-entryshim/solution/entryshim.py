"""entryshim — resolve an entry-point spec and RUN it, capturing the exit code
the terminal would see. Reference solution.
"""
from __future__ import annotations

import importlib


def run_entry(spec: str, argv: list[str], stdout, stderr) -> int:
    """Resolve `spec` (module:attr) and call it as callable(argv, stdout, stderr),
    returning the exit code the terminal would see.

    This is what a generated console-script wrapper does: import the module,
    getattr the callable, run it, and normalise however-it-finishes into one int.
    """
    # --- resolve (like k7a's resolve_entry); a failure here is a shim error, not
    # a crash: report it and exit 1, the way a launcher would. ---
    try:
        if ":" not in spec:
            raise ValueError(f"no ':' in entry-point spec: {spec!r}")
        module_path, _, attr_path = spec.partition(":")
        obj = importlib.import_module(module_path)
        for name in attr_path.split("."):
            obj = getattr(obj, name)
    except (ValueError, ImportError, AttributeError) as exc:
        stderr.write(f"entryshim: cannot resolve {spec!r}: {exc}\n")
        return 1

    # --- invoke, and normalise every way it can finish into one integer ---
    try:
        result = obj(argv, stdout, stderr)
    except SystemExit as exc:
        # The callable stopped the program itself. SystemExit(None) -> 0,
        # SystemExit(int) -> that int, SystemExit(str) -> message on stderr + 1.
        code = exc.code
        if code is None:
            return 0
        if isinstance(code, int):
            return code
        stderr.write(f"{code}\n")
        return 1
    return 0 if result is None else int(result)
