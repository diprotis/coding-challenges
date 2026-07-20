# c8 — `mkmember` (challenge)

**Difficulty:** Stretch · **Concepts:** scaffolding a workspace member end to end, patching a real root `pyproject.toml`, `src` layout + console script + build backend + sources wiring · **Phase:** [08 — uv workspaces](../../08-uv-workspaces.md)

## The situation

Every new challenge in a `uv` workspace starts with the same tedious ritual: make the
member directory, write its `pyproject.toml` (build backend, `src` layout, console
script), drop in a stub package, *and* teach the root workspace to depend on it and
resolve it locally. Do any part by hand and you'll eventually typo a script mapping or
forget the `[tool.uv.sources]` line and spend twenty minutes wondering why `uv run`
can't find your command. You're building the tool that does it in one shot — the
scaffolder behind this repo's own `/new-challenge`, minus the fixture downloads.

Given a workspace `root`, a `slug` (the directory name under `challenges/`), a
`dist_name` (the distribution/package name), and a `command` (the console-script name),
`mkmember` must:

1. Create `root/challenges/<slug>/` containing a **`pyproject.toml`** that names the
   distribution `dist_name`, declares the console script `command = "<dist_name>.cli:main"`,
   uses the **hatchling** build backend, and packages `src/<dist_name>` into the wheel —
   the same shape as this repo's `challenges/01-wc/pyproject.toml`.
2. Lay out a **`src` layout** package: `src/<dist_name>/__init__.py` and
   `src/<dist_name>/cli.py`, where `cli.py` defines a stub `def main() -> None:` that
   raises `NotImplementedError` (a member starts *un*-implemented — the operator writes
   the real code). Also create an empty `tests/` directory.
3. **Patch `root/pyproject.toml` in place** so the root now depends on `dist_name` and
   sources it from the workspace: add `dist_name` to `[project].dependencies` and add
   `dist_name = { workspace = true }` under `[tool.uv.sources]`. Every other part of the
   root file (its existing members, dependency groups, pytest config, the pre-existing
   `ccwc` wiring) must survive untouched.

Return a `dict` whose values are the paths you created or modified.

## Required entry point

```python
def mkmember(root: str, slug: str, dist_name: str, command: str) -> dict:
    """Scaffold a new workspace member under ROOT and wire it into the root pyproject.

    Returns a dict mapping role -> created/modified path (as strings).
    """
```

The `root` you're given already contains a real workspace-root `pyproject.toml` (the
kind from phase 8.2, with `[tool.uv.workspace]`, `[tool.uv.sources]`, dependency groups,
and pytest config) and an existing `challenges/` directory.

## One end-to-end example

```python
paths = mkmember("/tmp/ws", "02-json", "ccjson", "ccjson")

# a new member exists, laid out src-style with a hatchling pyproject...
#   /tmp/ws/challenges/02-json/pyproject.toml       ([project.scripts] ccjson = "ccjson.cli:main")
#   /tmp/ws/challenges/02-json/src/ccjson/__init__.py
#   /tmp/ws/challenges/02-json/src/ccjson/cli.py    (def main() -> None: raise NotImplementedError)
#   /tmp/ws/challenges/02-json/tests/
# ...and the root now sources it from the workspace:
#   /tmp/ws/pyproject.toml  ->  [tool.uv.sources] ccjson = { workspace = true }, ccjson in dependencies
# The pre-existing ccwc wiring in the root is still intact.
```

## Constraints

- Standard library only. Read TOML with `tomllib`; you may build/patch the root TOML as
  text (no TOML writer needed).
- After the run, both the member `pyproject.toml` and the patched root `pyproject.toml`
  must parse cleanly with `tomllib`.
- Don't clobber the root's existing members, dependency groups, or the `ccwc` source
  mapping. A patch, not a rewrite.

<details><summary>Hint (only open if stuck)</summary>

Split the job in two: (a) *write* the member files from string templates — the member
`pyproject.toml` is the phase-6/7 shape you already know, and the `cli.py` is a
three-line stub; (b) *patch* the root by parsing it with `tomllib` to see what's already
there, then editing the raw text to insert the two new lines. Inserting a
`dependencies` element just before the array's closing `]`, and a `[tool.uv.sources]`
line just after that section header, keeps everything else byte-for-byte intact.
</details>

## Run the judge

```bash
python3 -m pytest c8-mkmember
```
