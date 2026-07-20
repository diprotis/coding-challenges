# c6 — `pyprojectlint`

**Difficulty:** Hard (challenge) · **Concepts:** `pyproject.toml` validation, `tomllib`, entry-point resolution, CI publish gate · **Phase:** [06 — `pyproject.toml` & the `src` layout](../../06-pyproject.md)

## The situation

Your team publishes several small CLIs to an internal index. Twice now a release has gone
out broken: once because the `pyproject.toml` was missing a `version` (the build backend
guessed, and shipped `0.0.0`), and once because a `[project.scripts]` entry pointed at a
package name that had been renamed — the install "succeeded" but typing the command blew
up with `ModuleNotFoundError` on a teammate's laptop.

You're adding a **pre-publish gate** to CI: a linter that reads a project's
`pyproject.toml` and refuses the release (non-zero exit) if it's not fit to ship. It runs
before the build, so it must lean only on the file and the source tree on disk — no
installing, no importing, no network.

## What "fit to ship" means here

- The `[project]` table must declare the essentials: `name`, `version`, and
  `requires-python`.
- There must be a `[build-system]` table that names a `build-backend` — the thing that
  will actually build the wheel.
- If the project declares console scripts under `[project.scripts]`, each one must
  **resolve against the code that's actually on disk** — a script is a promise that a
  command will work after install, and a promise you can't keep should fail the gate, not
  the user.
- A `pyproject.toml` that is missing or that doesn't even parse as TOML is itself a
  failure — report it, don't crash.

A clean project returns exit code `0` and no messages. Anything else returns exit code `1`
and one or more human-readable messages naming what's wrong (wording is yours; the CI log
is for humans).

## Signature

```python
def pyprojectlint(root: str) -> tuple[int, list[str]]:
    """Lint root/pyproject.toml. Return (exit_code, messages).

    exit_code is 0 iff the project is fit to ship (messages empty), else 1.
    """
```

## End-to-end example

Given a project laid out like the real `ccwc` in this repo:

```
myproj/
├── pyproject.toml          # [project] name/version/requires-python, [build-system], [project.scripts]
└── src/
    └── ccwc/
        └── __init__.py
```

where `pyproject.toml` declares `ccwc = "ccwc.cli:main"` and `src/ccwc/` exists:

```python
pyprojectlint("myproj") == (0, [])
```

Break any one of those guarantees and the call returns `(1, [<at least one message>])`.

## Constraints

- Parse with `tomllib` (stdlib, Python 3.11+). Read-only: never write, install, or import
  the target project.
- Deterministic and offline. Standard library only.
- Return a real `tuple[int, list[str]]`; the exit code and the emptiness of the message
  list must agree (0 ⇔ empty).

## Hint

<details><summary>One hint — turning an entry target into a path to check</summary>

A `[project.scripts]` value looks like `"pkg.module:func"`. The importable top-level
package is everything before the first `.` (or before the `:` if there's no dot). To check
that package "exists on disk" without importing it, test for its directory under the src
layout (and allow the flat layout too). Everything else is `dict` lookups on the parsed
TOML.
</details>

## Run the judge

```bash
python3 -m pytest c6-pyprojectlint
```
