# Notes — `pyprojectlint`

## Shape of the solution

Four checks, in order of "can I even proceed?":

1. **File present + parseable.** `path.is_file()`, then `tomllib.loads(...)` inside a
   `try/except tomllib.TOMLDecodeError`. Both failures are *terminal* — you can't lint a
   file you can't read — so they `return 1, [...]` immediately rather than accumulate.
2. **`[project]` essentials.** A `dict.get("project", {})` then membership checks for
   `name`, `version`, `requires-python`. Using `.get` with a default means a totally
   missing `[project]` degrades gracefully instead of `KeyError`-ing.
3. **`[build-system]` names a backend.** The table must exist and carry `build-backend`.
4. **Entry points resolve.** For each `[project.scripts]` target, derive the top-level
   package and confirm it's on disk.

Then the contract in one line:

```python
return (0, []) if not messages else (1, messages)
```

Exit code and message-list emptiness can never disagree, which is exactly what the judge's
`_assert_contract` pins.

## The load-bearing trick: entry target → package name

A console-script value is `"pkg.module:func"`. The *importable top-level package* is the
first dotted component of the part before the colon:

```python
def _top_package(entry: str) -> str:
    return entry.split(":", 1)[0].split(".", 1)[0]
```

- `"ccwc.cli:main"` → `"ccwc"`
- `"hexpeek:main"`  → `"hexpeek"` (no module dots)
- `"a.b.c:f"`       → `"a"`

Then "does it exist?" is a filesystem check, not an import: `src/<pkg>/` (src layout) or
`<pkg>/` (flat layout). We deliberately **don't** import it — importing runs code, needs
the deps installed, and is exactly the thing that isn't safe in a pre-build CI gate.

## The hidden edge (why this challenge is Hard)

The README lists missing fields and malformed TOML, but the judge also builds a project
whose `pyproject.toml` is *perfect* yet whose script points at a package that isn't on
disk (`test_script_points_at_missing_package_fails`). This is the real-world bug from the
scenario: `pip install .` succeeds — the metadata is valid — and then the command
`ModuleNotFoundError`s on the user's machine, because the entry point is a dangling
pointer. A metadata-only validator (`name`/`version`/backend present ✔) sails right past
it. Catching it is the whole point of *this* gate: cross-check the declaration against the
tree. That's why the check is check #4, not an afterthought.

Two supporting edges the judge also checks: a flat-layout package (`<pkg>/` at root, no
`src/`) must still *pass* the entry check, and a project with **no** `[project.scripts]`
table at all is valid — plenty of libraries ship zero console commands.

## How it maps to a real tool

This is `twine check`, `hatch build`'s pre-flight, and countless bespoke CI `publish`
gates in miniature. The pattern — parse the manifest with the real parser, then reconcile
what it *claims* against what's actually on disk — is how you stop a broken artifact from
reaching an index where a teammate will `pip install` it. `tomllib` in the stdlib (3.11+)
means the gate needs zero third-party dependencies to run.
