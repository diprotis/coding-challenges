# Notes — `entryshim`

## The shape

Two halves, mirroring what a real console-script wrapper does: **resolve**, then
**invoke** — with each half's failures normalised into a single integer.

```python
try:
    if ":" not in spec:
        raise ValueError(...)
    module_path, _, attr_path = spec.partition(":")
    obj = importlib.import_module(module_path)
    for name in attr_path.split("."):
        obj = getattr(obj, name)
except (ValueError, ImportError, AttributeError) as exc:
    stderr.write(f"entryshim: cannot resolve {spec!r}: {exc}\n")
    return 1

try:
    result = obj(argv, stdout, stderr)
except SystemExit as exc:
    code = exc.code
    if code is None:
        return 0
    if isinstance(code, int):
        return code
    stderr.write(f"{code}\n")
    return 1
return 0 if result is None else int(result)
```

## Resolution — same engine as k7a, but guarded

The import/`getattr` chain is exactly `resolve_entry` from k7a. The difference is *who
handles the failure*. k7a is a library helper, so it lets errors propagate; a **launcher**
must not crash when handed a bad spec — it reports and returns non-zero, the way your shell
prints `command not found` and sets `$?=127` rather than dumping a traceback. So here the
three resolution failures are caught together:

- **no `:`** → `ValueError` (grammar failure),
- **missing module** → `ModuleNotFoundError` (an `ImportError` subclass),
- **missing attribute** → `AttributeError` (the `getattr` walk fell off).

All three mean "couldn't find what to run" → one error line on `stderr`, return `1`.

## Invocation — the part the README made you discover

A console-script wrapper ends in `sys.exit(main())`, and `main` can finish three ways. The
shim has to turn each into the one number the terminal reports:

1. **Returns an `int`** → that's the exit code (`int(result)`).
2. **Returns `None`** → exit `0`. A function that just did its work and fell off the end
   *succeeded*; `sys.exit(None)` is status 0, so we match that.
3. **Raises `SystemExit`** → the callable stopped the program itself (a bare `sys.exit(2)`
   deep in the code, or `argparse` calling `sys.exit(2)` on a bad flag). We must **not**
   let that escape as an exception; we read `exc.code` and report it. `SystemExit(None)`
   (i.e. `sys.exit()` / bare `raise SystemExit`) is `0`; an int is that int; a *string*
   payload is an error message → print it, exit `1`. That's precisely the rule CPython's
   own top-level uses when a program raises `SystemExit`.

The `SystemExit` branch is the subtle one, and it's why the exercise says "think about
every way the callable can *finish*." A shim that only handled `return` would let a tool's
own `sys.exit(3)` blow up the launcher instead of becoming exit code 3.

## How it maps to a real tool

This *is* the generated `.venv/bin/ccwc`, made dynamic. That file hard-codes one recipe
(`from ccwc.cli import main; sys.exit(main())`); `run_entry` does the same
import-getattr-call for *any* spec and captures the status the same way `sys.exit` would
hand it to the OS. It's also, in spirit, `importlib.metadata.EntryPoint.load()` followed by
a call — the machinery every plugin system and every `pip install`ed command rides on. You
just wrote the magic under the magic.
