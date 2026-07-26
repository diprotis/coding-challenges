# Notes — `mkpyz`

## The idiom

```python
import zipapp

def make_pyz(source_dir, main, target):
    zipapp.create_archive(source_dir, target=target, main=main)
    return target
```

One call. `zipapp.create_archive` does two things that would be tedious to do by
hand with `zipfile`:

1. **Zips the source.** Everything under `source_dir` goes into the archive at
   `target`.
2. **Generates `__main__.py`.** Because you passed `main="cli:main"`, it writes a
   `__main__.py` into the zip whose body is essentially `import cli; cli.main()`.
   That file is what makes the zip *executable* — `python target.pyz` runs it.

`create_archive` returns `None` (it writes a file as a side effect), so the
function returns `target` itself. That's a small ergonomic choice: a CI caller can
write `artifact = make_pyz(...)` and pass it straight to an upload step.

## Why not `zipfile`?

You *could* build the zip yourself and add a `__main__.py`, but you'd be
reimplementing `zipapp` — including getting the `__main__.py` shim exactly right
(the `import module; module.func()` form, the shebang handling, the compression).
`zipapp` is the batteries-included way; it exists precisely so you don't hand-roll
this.

## The naming gotcha

The module is `mkpyz.py`, not `zipapp.py`. A local file named `zipapp.py` sits at
the front of `sys.path` when pytest runs from the item's directory, so
`import zipapp` would import *your* file instead of the standard library — and your
file has no `create_archive`. Naming the tool after what it does (`mkpyz`) sidesteps
the collision. It's a real lesson: never name a module after a stdlib module you
also need to import.

## How it maps to a real tool

This is exactly what `python -m zipapp src/pkg -m "cli:main" -o out.pyz` does — the
CLI is a thin wrapper over `create_archive`. Real projects ship pure-Python CLIs
this way: one `.pyz` file, no install, runs on any box with a `python3`. Add
`interpreter="/usr/bin/env python3"` (the `-p` flag) and the `.pyz` gains a shebang
so `./out.pyz` runs without typing `python` — which is what the `k9b-shebang` kata
is about.
