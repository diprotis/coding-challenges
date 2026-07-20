# p08 — `packagetaskcli` (project · ends Part C)

**Difficulty:** Stretch · **Concepts:** the whole packaging arc — `src` layout (phase 6) + console-script entry point (phase 7) + workspace member wiring (phase 8) · **Phase:** [08 — uv workspaces](../../08-uv-workspaces.md)

## The situation

Back in the phase-5 project you built `taskcli`, a small task manager with `add`/`list`
subcommands. It works — as a loose script. This project is the capstone of Part C:
turn that script into a **proper installable workspace member**, the way `ccwc` lives in
this repo. Packaging is the deliverable; the tool's logic is a given.

So this project is **self-contained** — you don't need your phase-5 code. Your job is the
*packaging around* a minimal `taskcli`: lay out the member, write its `pyproject.toml`,
and wire up a workspace root, such that the console-script entry point
`taskcli = "taskcli.cli:main"` resolves and runs.

Given an empty-ish `root`, `package_taskcli` must produce:

- A workspace **member** at `root/pkgs/taskcli/` with a **`src` layout**:
  - `src/taskcli/__init__.py`
  - `src/taskcli/cli.py` containing a **working** `main(argv=None) -> int` that supports
    at least two subcommands writing to a `--store` path:
    - `add <text> --store <path>` — append a task, return `0`.
    - `list --store <path>` — print the stored tasks, return `0`.
  - a member `pyproject.toml`: hatchling backend, `src/taskcli` wheel packages, and
    `[project.scripts] taskcli = "taskcli.cli:main"`.
- A workspace **root** `root/pyproject.toml` with
  `[tool.uv.workspace] members = ["pkgs/*"]`, `package = false`, and
  `[tool.uv.sources] taskcli = { workspace = true }` plus `taskcli` in `dependencies`.

Return a `dict` of the paths you created.

## Required entry point

```python
def package_taskcli(root: str) -> dict:
    """Create a `taskcli` workspace member (src layout + pyproject) and a root
    workspace pyproject under ROOT. Return a dict of created paths (strings)."""
```

## Milestones (the acceptance suite checks each)

1. **Member tree + valid pyproject.** All member files exist; the member
   `pyproject.toml` parses with `tomllib` and maps `taskcli` →
   `"taskcli.cli:main"` with a hatchling backend and `src/taskcli` wheel packages.
2. **Root workspace config valid.** The root `pyproject.toml` parses; it has
   `members = ["pkgs/*"]`, `package = false`, and sources `taskcli` from the workspace.
3. **The entry point resolves and runs.** The acceptance test reads the
   `"taskcli.cli:main"` string, puts the member's `src` on `sys.path`, imports the module,
   grabs `main`, and asserts:
   ```python
   main(["add", "buy milk", "--store", str(store)]) == 0
   main(["list", "--store", str(store)]) == 0
   ```
   with `store` a fresh file under `tmp_path`. This is the same `module:func` resolution a
   real console script performs (phase 7) — proof the packaging actually wires up.

## Acceptance

```bash
python3 -m pytest p08-packagetaskcli
```

`test_packagetaskcli.py` runs all three milestones against a `tmp_path` root. Ship it
green.

## Constraints

- Standard library only (`argparse`/`json`/`pathlib` for the tool; `tomllib` is only used
  by the *judge*). No network, no `uv` invocation — this builds the *files*, and the test
  resolves the entry point in-process.
- `main` must persist across calls via the `--store` file, so a `list` after an `add`
  sees the added task. Choose any on-disk format (JSON is easy).
- The member must be a real `src` layout: importable as `taskcli.cli` once `.../src` is on
  the path.

## Hints

<details><summary>Hint 1 — you've written every piece already</summary>

The member `pyproject.toml` is the `c8-mkmember` / `k6*` shape. The root is the
`k8b-wireworkspace` shape with `members = ["pkgs/*"]`. The only *new* code is a small but
*working* `main(argv=None) -> int` — an `argparse` parser with two subparsers
(`add`, `list`), each taking `--store`, reading/writing a JSON list. Return `0` on
success.
</details>

<details><summary>Hint 2 — how the test resolves the entry point</summary>

It does what phase 7 taught by hand: split `"taskcli.cli:main"` on `:` into
`("taskcli.cli", "main")`, insert `root/pkgs/taskcli/src` at the front of `sys.path`,
`importlib.import_module("taskcli.cli")`, then `getattr(mod, "main")`. So your `cli.py`
must be importable from that `src` dir and expose a top-level `main`.
</details>
