# k6b — `srclayout`

**Difficulty:** Medium · **Concepts:** the `src/` layout, why code must be installed to import, layout linting · **Phase:** [06 — `pyproject.toml` & the `src` layout](../../06-pyproject.md)

## The scenario

Your team just adopted the **src layout** — the package lives under `src/<pkg>/` instead
of loose in the repo root — because it forces tests to run against the *installed*
package, not whatever happens to be importable from the working directory. New repos keep
drifting: someone forgets the `pyproject.toml`, someone drops a package folder straight in
the root (the flat layout you're trying to leave behind), someone makes an empty `src/`.

You're writing the pre-build linter that catches these before CI even tries to build. It
walks a project directory and reports every layout problem it finds.

## The tool

This is a focused layout checker — the kind of rule you'd add to a `pre-commit` hook or a
`Makefile` `check` target. It mirrors the shape of the real
[`challenges/01-wc/`](../../../../challenges/01-wc/) tree: a `pyproject.toml` plus
`src/ccwc/__init__.py`.

## Signature

```python
def check_src_layout(root: str) -> list[str]:
    """Return a SORTED list of layout problems (empty list == OK)."""
```

## The exact problem strings

The judge asserts on these strings verbatim, so emit them **exactly**:

| condition | problem string |
|-----------|----------------|
| no `pyproject.toml` in `root` | `missing pyproject.toml` |
| no `src/` directory in `root` | `missing src/ directory` |
| `src/` exists but has no package (no `src/<pkg>/__init__.py`) | `no package under src/ (need src/<pkg>/__init__.py)` |
| a package sits in the root instead of under `src/` (a root-level dir, other than `src/`, that contains `__init__.py`) | `package '<name>' at repo root should be under src/` |

A **package** here means a directory containing an `__init__.py`. Return the problems
**sorted** (plain string sort). An empty list means the layout is correct.

When `src/` is missing, report only `missing src/ directory` — do not *also* report the
"no package under src/" problem (there's obviously no package under a directory that
isn't there).

## Examples

A correct src layout — `root/pyproject.toml` and `root/src/mypkg/__init__.py`:

```python
check_src_layout(root) == []          # nothing wrong
```

A repo missing its build file — only `root/src/mypkg/__init__.py`:

```python
check_src_layout(root) == ["missing pyproject.toml"]
```

The flat-layout mistake — `root/pyproject.toml`, a correct `root/src/mypkg/__init__.py`,
**and** a stray `root/legacy/__init__.py` in the root:

```python
check_src_layout(root) == ["package 'legacy' at repo root should be under src/"]
```

An empty `src/` — `root/pyproject.toml` and `root/src/` with nothing importable inside:

```python
check_src_layout(root) == ["no package under src/ (need src/<pkg>/__init__.py)"]
```

## Constraints

- Use the filesystem read-only: inspect `root`, don't create or modify anything.
- `tests/` (a directory with **no** `__init__.py`) is not a package and must not be
  flagged — a real repo keeps its tests beside `src/`, un-packaged.
- Return a **sorted** `list[str]`. Standard library only (`pathlib` is the clean choice).

## Hints

<details><summary>Hint 1 — three checks, one loop</summary>

Two checks are single `Path.exists()`/`is_dir()`/`is_file()` calls: `pyproject.toml` and
`src/`. The "package under src/" check iterates `src`'s children looking for a dir with an
`__init__.py`. The "package at root" check iterates `root`'s children the same way,
skipping `src` itself.
</details>

<details><summary>Hint 2 — what makes a directory a package</summary>

`(some_dir / "__init__.py").is_file()`. That's the classic test. So "is there a package
under src/?" is `any((child / "__init__.py").is_file() for child in src.iterdir() if
child.is_dir())`, and a root-level package is any `root` child dir (other than `src`) for
which the same is true.
</details>

## Run the judge

```bash
python3 -m pytest k6b-srclayout
```
