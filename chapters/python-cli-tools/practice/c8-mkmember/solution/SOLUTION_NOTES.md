# Notes — `mkmember`

## The shape of the solution

Two independent halves:

1. **Write the member** from string templates. The member `pyproject.toml` is the exact
   phase-6/7 shape (hatchling backend, `[project.scripts] <cmd> = "<dist>.cli:main"`,
   `[tool.hatch.build.targets.wheel] packages = ["src/<dist>"]`). The package is a
   `src` layout: `src/<dist>/__init__.py` plus a `cli.py` whose `main()` raises
   `NotImplementedError` — a member is born *un*-implemented on purpose.
2. **Patch the root** so it depends on the new dist and sources it from the workspace.

## Why patch text, not re-serialise

The stdlib has `tomllib` (a **reader**) but no writer. If you parsed the root to a dict
and re-emitted it, you'd need a TOML writer *and* you'd lose comments, key order, and
formatting. Instead: parse **only to decide** what's already present, then do a minimal
**text** edit —

- insert one `dependencies` element just before the array's closing `]`;
- insert one line right after the `[tool.uv.sources]` header.

Everything else — the existing `members`, `ccwc` wiring, `[dependency-groups]`,
`[tool.pytest.ini_options]` — is copied through untouched. That's what the judge's
"preserve" tests check.

## The hidden edge: idempotency

The judge calls `mkmember` **twice** for the same member and asserts the root file is
*byte-identical* the second time and that `ccjson` appears exactly once in both
`dependencies` and `[tool.uv.sources]`. The guard is the `tomllib` parse at the top of
`_patch_root`: `if dist_name not in deps` / `if dist_name not in sources`. A second run
sees the entries already there and does nothing. `mkdir(parents=True, exist_ok=True)` and
overwriting the member files (with identical content) make the file-writing half
re-runnable too.

There's a subtle bug worth calling out because it's easy to write: when you find the
closing `]` of the `dependencies` array and want to stop scanning, set your "in the
array" flag back to `False`. If you instead leave it `True`, the *next* array's closing
`]` — the `dev = [...]` under `[dependency-groups]` — also gets an element appended, and
you've silently added your dist to the dev group. A single flag flip is the difference.

## How it maps to a real tool

This is precisely what this repo's `/new-challenge` command does (minus downloading
fixture data): it creates `challenges/NN-slug/` with a stub `main()` that raises
`NotImplementedError`, registers the member in the root `pyproject.toml`'s
`[tool.uv.sources]`, and commits. Compare the real files: the member mirrors
`challenges/01-wc/pyproject.toml` and the root patch adds the same
`<dist> = { workspace = true }` line that `ccwc` already has. After `mkmember`, a
`uv sync` would install the new member editable and `uv run <cmd>` would find its console
script.
