# Notes — `dashm`

## The idiom

```python
return f"from .cli import {entry_func}\n\nraise SystemExit({entry_func}())\n"
```

One f-string. The literal source of the file `python -m yourpkg` will execute:

```python
from .cli import main

raise SystemExit(main())
```

Two statements, and every character earns its place:

- **`from .cli import main`** — a *relative* import. The leading dot means "the `cli`
  module in the same package as this `__main__.py`," so it keeps working regardless of what
  the package is named or where it's installed. (An absolute `from ccwc.cli import main`
  would hard-code the package name; the relative form doesn't.)
- **`raise SystemExit(main())`** — run `main`, and use its return value as the process
  exit code. `raise SystemExit(x)` is exactly `sys.exit(x)`: an int becomes the status,
  `None` becomes `0`. A bare `main()` would run the code but always exit `0`, throwing away
  any non-zero status the function tried to signal — so `python -m ccwc bad.txt && echo ok`
  would wrongly print `ok`.
- **The newlines** — a blank line between the statements (PEP 8 breathing room) and a
  trailing `\n` because text files end in a newline.

## Why generate it instead of hand-writing it?

Because it's the same two lines every single time, and the *only* thing that ever varies is
the entry function's name. Parameterising `entry_func` turns "remember the exact idiom and
retype it per project" into one tested function. That's the same instinct behind the k6a
`writepyproject` kata: boilerplate you author once, correctly, beats boilerplate you retype.

## How it maps to a real tool

`__main__.py` is Python's package-level answer to `if __name__ == "__main__":`. When you run
`python -m ccwc`, the interpreter finds `ccwc/__main__.py` and runs it as the main module —
no install, no `PATH` entry, no console script required. It's the developer-and-CI door into
a tool (contrast the `ccwc` console script, which needs an install). Real projects ship this
file verbatim: `pip` itself is runnable as `python -m pip` precisely because it has a
`pip/__main__.py` shaped exactly like this.
