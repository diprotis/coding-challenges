# Notes — `packagetaskcli`

## What this project actually exercises

The tool logic is trivial on purpose — the *deliverable* is the packaging that makes
`taskcli` behave like `ccwc` in this repo. Three phase-C ideas snap together:

- **`src` layout (phase 6).** The package lives at `pkgs/taskcli/src/taskcli/`. Nothing
  is importable as `taskcli` until `.../src` is on `sys.path` — which is precisely what an
  editable install (or the acceptance test) arranges. The wheel is told where to look via
  `[tool.hatch.build.targets.wheel] packages = ["src/taskcli"]`.
- **Console-script entry point (phase 7).** `[project.scripts] taskcli = "taskcli.cli:main"`
  is the `module:func` string a launcher resolves at runtime. The acceptance test resolves
  it *by hand* — `"taskcli.cli:main".partition(":")` → import `taskcli.cli` → `getattr(mod,
  "main")` → call — which is exactly what the generated `taskcli` shim does.
- **Workspace member (phase 8).** The root `pyproject.toml` has
  `members = ["pkgs/*"]`, `package = false`, and `[tool.uv.sources] taskcli =
  { workspace = true }` with `taskcli` in `dependencies`. That's the full wiring: *what*
  to install and *from where* (the local member, not PyPI).

## The one bit of real code

`main(argv=None) -> int` is a two-subcommand `argparse` parser (`add`, `list`), each with
a required `--store`, persisting a JSON list. Two design points the judge leans on:

- **`argv=None`** lets `parser.parse_args(argv)` fall back to `sys.argv[1:]` when called as
  a real CLI, while the test passes an explicit list. This is the standard testable-`main`
  shape.
- **Return an `int`.** `add`/`list` return `0`; the console-script wrapper is what turns
  that into a process exit code. Returning (not `sys.exit`-ing) is what lets the test call
  `main([...]) == 0`.

## Why the test cleans `sys.modules`

The member is built fresh under `tmp_path` on every test, but `import taskcli.cli` caches
in `sys.modules`. Without deleting stale `taskcli*` entries before importing, a second test
would silently re-use the first build. The suite drops them and removes the `src` dir from
`sys.path` in a `finally`, so entry-point resolution always targets the current tmp build —
the same hygiene you'd want in any dynamic-import code.

## How it maps to this repo

Line this member up against the real thing:

| this project | this repo |
|---|---|
| `pkgs/taskcli/pyproject.toml` → `[project.scripts] taskcli = "taskcli.cli:main"` | `challenges/01-wc/pyproject.toml` → `[project.scripts] ccwc = "ccwc.cli:main"` |
| root `[tool.uv.workspace] members = ["pkgs/*"]`, `package = false` | root `members = ["challenges/*"]`, `package = false` |
| root `[tool.uv.sources] taskcli = { workspace = true }` | root `[tool.uv.sources] ccwc = { workspace = true }` |

Drop this member into an actual `uv` workspace, `uv sync`, and `uv run taskcli add "buy
milk" --store tasks.json` would work — because `ccwc` in this repo is wired the identical
way. That's the capstone of Part C: you can now take any script and make it a
first-class, installable, runnable workspace member.
