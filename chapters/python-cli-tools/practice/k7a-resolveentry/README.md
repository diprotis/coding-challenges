# k7a — `resolveentry`

**Difficulty:** Medium · **Concepts:** the `module:attr` grammar, `importlib.import_module`, walking dotted attributes with `getattr` · **Phase:** [07 — Entry points & `python -m`](../../07-entry-points.md)

## The scenario

You're writing a mini task-runner — a little launcher that reads a config file full of
entry-point strings like `"myproj.tasks:build"` and runs whichever one the user names.
Before you can *run* a task, you have to *find* it: turn that string into the actual
callable object. This is the exact job the Python packaging machinery does every time it
generates a console script from `ccwc = "ccwc.cli:main"` — split the recipe on the colon,
import the left, look up the right. Build that resolver.

## The tool

`resolve_entry` is the heart of every entry-point system — `pip`, `hatch`, `pytest`'s
plugin loader, and `importlib.metadata.EntryPoint.load()` all do this same split-import-
getattr dance. You're reimplementing it from first principles so the "magic" of console
scripts becomes three lines you could write yourself.

## Signature

```python
from typing import Callable

def resolve_entry(spec: str) -> Callable:
    """Resolve an entry-point spec 'module.path:attr.path' to the callable it names."""
```

## Examples

```python
import os.path, json

fn = resolve_entry("os.path:join")
assert fn is os.path.join          # the REAL function, not a copy
assert fn("a", "b") == "a/b"       # call it to confirm

assert resolve_entry("json:dumps")({"a": 1}) == '{"a": 1}'

# dotted attribute path walks with repeated getattr:
oc = resolve_entry("collections:OrderedDict.fromkeys")
assert dict(oc(["x", "y"])) == {"x": None, "y": None}
```

```python
# a spec with no ':' is not a valid recipe — reject it
resolve_entry("os.path")           # raises ValueError

# the left side must be importable; if it isn't, the ImportError propagates
resolve_entry("no_such_module_zzz:thing")   # raises ImportError
```

## Constraints

- Split on the **first** `:` only. Left = a dotted **module** path; right = a dotted
  **attribute** path (one or more names separated by `.`).
- Import the module with `importlib.import_module`, then walk the attribute path with
  `getattr` (support nested attrs like `Class.method`).
- If `spec` has no `:`, raise `ValueError`.
- Do **not** catch `ImportError` — if the module doesn't exist, let it propagate to the
  caller unchanged. (A launcher wants to *see* that error, not swallow it.)
- Standard library only. Deterministic and offline — every target here is a stdlib name.

## Hints

<details><summary>Hint 1 — how to split without over-splitting</summary>

`spec.partition(":")` gives you `(left, ":", right)` in one call and only splits on the
*first* colon. Check whether the middle element is empty (or just test `":" not in spec`)
to decide whether to raise `ValueError`.
</details>

<details><summary>Hint 2 — the right side can have dots</summary>

`"OrderedDict.fromkeys"` is two lookups, not one. Split the right side on `.` and loop:
start from the module object, and reassign `obj = getattr(obj, name)` for each name. After
the loop, `obj` is your callable.
</details>

<details><summary>Hint 3 — don't guard the import</summary>

You do not need a `try/except` around `import_module`. If the module is missing it raises
`ImportError` (actually `ModuleNotFoundError`, a subclass) on its own — and the judge
*wants* that to propagate. Your only explicit `raise` is the `ValueError` for a missing
colon.
</details>

## Run the judge

```bash
python3 -m pytest k7a-resolveentry
```
