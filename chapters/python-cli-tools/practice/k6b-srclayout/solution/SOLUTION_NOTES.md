# Notes — `srclayout`

## The idiom

One predicate does most of the work — "is this directory a package?":

```python
def _is_package(d: Path) -> bool:
    return d.is_dir() and (d / "__init__.py").is_file()
```

Then the three checks read like the rules themselves:

```python
if not (base / "pyproject.toml").is_file():
    problems.append("missing pyproject.toml")

src = base / "src"
if not src.is_dir():
    problems.append("missing src/ directory")
elif not any(_is_package(c) for c in src.iterdir()):
    problems.append("no package under src/ (need src/<pkg>/__init__.py)")

for child in base.iterdir():
    if child.name != "src" and _is_package(child):
        problems.append(f"package '{child.name}' at repo root should be under src/")

return sorted(problems)
```

## Why the `elif` matters

The "no package under src/" check hangs off the `else` of "does src/ exist?" — if there's
no `src/` at all, reporting *both* "missing src/" and "no package under src/" is noise. A
good linter reports the **root cause** once, not every downstream symptom. That's the one
edge the judge pins with `NO_PKG_UNDER_SRC not in result`.

## Why `sorted`

Returning a sorted list makes the output **deterministic** regardless of `iterdir()`'s
filesystem-dependent order. A linter whose output reorders between runs is impossible to
diff in CI or snapshot in a test. Sorting is the cheap way to a stable contract — and it's
why the judge can assert exact lists rather than "contains".

## `tests/` is not a package — on purpose

`tests/` has no `__init__.py`, so `_is_package` returns `False` and it's never flagged.
That's the correct real-world shape: in a src layout your tests live *beside* `src/`, not
inside it, and they stay un-packaged so they import the *installed* package (the thing
users get) rather than a sibling source tree. Look at the real
`challenges/01-wc/` tree — `src/ccwc/` next to `tests/` — it's exactly this.

## How it maps to a real tool

This is a `pre-commit` hook or a `make check` gate in miniature. Tools like `hatch`,
`flit`, and `check-manifest` do richer versions of the same idea: inspect the project tree
before building and refuse if the layout doesn't match what the build backend expects.
Catching "there's no package under src/" *before* `pip install .` turns a confusing build
error into a one-line, actionable message.
