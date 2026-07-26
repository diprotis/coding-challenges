# Phase 8 — `uv` workspaces

> **In one line:** a workspace is a monorepo of related packages that share **one lockfile and one virtualenv**, so `uv sync` installs them all editable and `uv run <cmd>` runs any of them without activation. **Assumes:** phase 7 (entry points make *one* package runnable — workspaces make *many* packages share one env).

## The hook

You've packaged `ccwc`. Next month you build a `ccjson` pretty-printer, then a `ccbase64` codec. Three tools, three `pyproject.toml` files. The naive path is three folders, each with its own `.venv` and its own resolved dependency set. Now `pytest` is installed three times, at three slightly different versions, and a bug fix you make to a shared helper in one project isn't visible in the others until you reinstall. That's **drift**, and it's exactly what this repo avoids: open the root `pyproject.toml` and there's **one** `[tool.uv.workspace]`, **one** `.venv`, **one** `uv.lock` serving every challenge. This phase is about that file — and this repo *is* the worked example.

## 8.1 What a workspace IS

**Intuition.** A *workspace* is a set of packages that live in one repository and are resolved and installed **together**, against a single shared lockfile and a single shared virtualenv. If you've met Cargo workspaces (Rust) or npm workspaces (JavaScript), it's the same idea: a *root* that owns the environment, and *members* that are ordinary packages discovered underneath it. The payoff is consistency — every member sees the same version of every dependency — and immediacy — because members are installed **editable**, editing a member's source is live in the shared venv with no reinstall step.

**Worked example.** This repo. The root is `coding-challenges/`; the only member today is `challenges/01-wc/`, whose distribution is named `ccwc`. There is exactly one `.venv/` and one `uv.lock` at the repo root. When you add challenge 02, it becomes a second member under the same root, drawing from the same `.venv` and recorded in the same `uv.lock`. Contrast the drift-prone alternative: a separate venv per challenge, `pytest` duplicated and version-skewed across them.

**Diagram.**

![One workspace root owns the single .venv and single uv.lock (orange); the glob `challenges/*` discovers members like `ccwc`; each member is its own installable package but shares the root's env.](assets/figures/fig-8-workspace-structure.png)

**Code anchor** — the real root, `pyproject.toml` (repo root):

```toml
[tool.uv.workspace]
members = ["challenges/*"]
```

That one table is what makes this repo a workspace at all. Everything else in this phase hangs off it.

> **Quick check:** you have `ccwc`, `ccjson`, and `ccbase64` as three separate projects with three `.venv`s. What concretely goes wrong that a workspace fixes? <details><summary>Answer</summary>Version **drift** and duplication: `pytest` (and every other shared dep) is installed three times and can resolve to three different versions, so "works in my project" stops being reliable. Cross-package changes also aren't live — you must reinstall to see them. A workspace gives you one lockfile (uniform versions) and one venv (editable installs, instant cross-package edits).</details>

## 8.2 The root config, line by line

Here is the repo's **entire** root `pyproject.toml`, which you should read as the canonical example:

```toml
[project]
name = "coding-challenges"
version = "0.1.0"
description = "Workspace root for codingchallenges.fyi solutions"
requires-python = ">=3.12"
dependencies = ["ccwc"]

[tool.uv]
package = false

[tool.uv.workspace]
members = ["challenges/*"]

[tool.uv.sources]
ccwc = { workspace = true }

[dependency-groups]
dev = ["pytest>=8"]

[tool.pytest.ini_options]
testpaths = ["challenges"]
```

Reading it top to bottom:

- **`[tool.uv.workspace] members = ["challenges/*"]`** — the glob that *discovers* members. Any directory matching `challenges/*` that contains a `pyproject.toml` is a member. `*` matches exactly **one** path segment: `challenges/01-wc` matches; `challenges/01-wc/src` does **not** (that's the k8a kata).
- **`[tool.uv] package = false`** — the root is an **orchestrator, not a package**. It won't be built into a wheel or installed as importable code; its job is only to own the workspace and the shared env. (Contrast phase 6, where a *member* sets a build backend precisely *because* it is installable.)
- **`dependencies = ["ccwc"]`** — the root *depends on* the member, so `uv sync` pulls it into the shared venv. Without this line, `ccwc` is a member but nobody asked for it to be installed.
- **`[tool.uv.sources] ccwc = { workspace = true }`** — resolve the name `ccwc` **from the workspace**, not from PyPI. This is the crucial redirect: `dependencies = ["ccwc"]` says *what*, and this says *from where* — the local member, installed editable.
- **`[dependency-groups] dev = ["pytest>=8"]`** — shared dev-only dependencies, installed into the one venv for everybody. This is why `uv run pytest` works from anywhere in the repo.

> **Quick check:** what does `package = false` mean for the root, and why isn't it also on `challenges/01-wc`? <details><summary>Answer</summary>It tells uv the **root** is not itself an installable package — no wheel is built for `coding-challenges`, it just orchestrates the workspace and owns the env. The member `challenges/01-wc` omits it (defaults to being a package) because it *is* installable: it has a build backend and a console script, so it gets built and installed editable.</details>

## 8.3 The member config

A member is nothing special — it's a normal package, exactly the phase-6/7 file. Membership is purely: *matches the glob* **and** *has a `pyproject.toml`*. Here's the real member, `challenges/01-wc/pyproject.toml`:

```toml
[project]
name = "ccwc"
# ...
[project.scripts]
ccwc = "ccwc.cli:main"

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[tool.hatch.build.targets.wheel]
packages = ["src/ccwc"]
```

Nothing in that file mentions the workspace. It declares its distribution name (`ccwc`), its console-script entry point (phase 7), and its build backend + `src` layout (phase 6). The *root* references it by name; the member just sits there being an ordinary installable package.

## 8.4 The commands — the payoff

This is where a workspace earns its keep. From the repo's `README.md` "Running" section:

```bash
uv sync                                  # build/refresh the shared .venv from uv.lock
uv run ccwc -c challenges/01-wc/tests/fixtures/test.txt   # run the member's console script
uv run pytest                            # run pytest from the shared venv
uv run pytest challenges/01-wc           # scope pytest to one member
```

- **`uv sync`** reads the root + every member's requirements, resolves them once into `uv.lock`, and materialises the single `.venv/` with **every member installed editable**. Editable (phase 6's `src` layout paying off) means the venv points *at your source tree* — edit `src/ccwc/cli.py`, rerun, no reinstall.
- **`uv run <cmd>`** runs a console script or Python **inside that venv without activating it**. `uv run ccwc` finds the entry point uv installed for the `ccwc` member (phase 7's `ccwc = "ccwc.cli:main"`) and calls it. `uv run pytest` runs the dev-group pytest.
- **`uv.lock`** is the single source of truth for resolved versions — **commit it**. `uv add <pkg>` / `uv lock` update it.

![`uv sync` reads the pyproject files + lock and builds the shared venv **once**, with `ccwc` installed editable pointing at `challenges/01-wc/src`; `uv run` then just uses that env — no activation.](assets/figures/fig-8-uv-sync-flow.png)

> **Quick check:** after `uv sync`, you edit `src/ccwc/cli.py`. Do you need to reinstall before `uv run ccwc` sees the change? <details><summary>Answer</summary>No. `uv sync` installs members **editable**, so the venv imports straight from `challenges/01-wc/src`. Your edit is live on the next `uv run ccwc`. That's the whole reason the `src` layout (phase 6) and editable installs pair up.</details>

## 8.5 Adding a new member

This is the c8 challenge and the p08 project in miniature. To add challenge 02:

1. Create a directory matching the glob — `challenges/02-json/` — with a valid `pyproject.toml` (distribution name, `[project.scripts]`, hatchling backend, `src/<pkg>` layout) and a `src/<pkg>/` package. That alone makes it a *discovered* member.
2. If the root (or another member) should **depend** on it, add it in two places in the root file: `dependencies = ["ccwc", "ccjson"]` (the *what*) and `[tool.uv.sources] ccjson = { workspace = true }` (the *from where*).
3. `uv sync` — uv re-resolves, updates `uv.lock`, and installs the new member editable into the shared venv. Now `uv run ccjson` works.

That three-step dance — scaffold a member, wire the root sources, re-sync — is exactly what this repo's `/new-challenge` automation does, and exactly what you'll write by hand in the practice below.

## Exercises

**E8.1 — Trace `uv run ccwc` end to end (reader-solved).** Using *only* this repo's two real `pyproject.toml` files, explain every step from typing `uv run ccwc -c file.txt` to the counting code executing. <details><summary>Answer</summary>1. `uv run` ensures the shared `.venv` is in sync with `uv.lock` (syncing first if needed). 2. It looks up the command `ccwc` among the console scripts installed in that venv. That script exists because the **member** `challenges/01-wc/pyproject.toml` declares `[project.scripts] ccwc = "ccwc.cli:main"`, and the **root** both depends on `ccwc` (`dependencies = ["ccwc"]`) and sources it from the workspace (`[tool.uv.sources] ccwc = { workspace = true }`), so `uv sync` installed it editable. 3. The generated `ccwc` launcher imports the module `ccwc.cli` and calls its `main` (phase 7's `module:func` resolution). 4. Because the install is editable with a `src` layout (`packages = ["src/ccwc"]`), `ccwc.cli` is imported straight from `challenges/01-wc/src/ccwc/cli.py` — your live source. 5. `main()` reads `sys.argv` (`["-c", "file.txt"]`), does its work, returns an exit code. No venv was ever activated; `uv run` handled it.</details>

**E8.2 — Prove the editable install (hands-on).** In this repo, run:

```bash
uv sync
uv run python -c "import ccwc; print(ccwc.__file__)"
```

Confirm the printed path points **into** `challenges/01-wc/src/ccwc/` — not into `.venv/lib/.../site-packages/`. That path *is* the proof that the member is installed editable: the import resolves to your working tree, so edits are live. (If it points into `site-packages`, the install isn't editable — check the member's `src` layout and re-sync.)

**Practice:** now do [`practice/k8a-ismember`](practice/k8a-ismember/) (decide if a path is a member, uv's glob rule) and [`practice/k8b-wireworkspace`](practice/k8b-wireworkspace/) (emit the `[tool.uv.sources]` wiring), then the challenge [`practice/c8-mkmember`](practice/c8-mkmember/) (scaffold a whole new member + patch the root, idempotently), and finally the Part-C-closing project [`practice/p08-packagetaskcli`](practice/p08-packagetaskcli/) (turn your phase-5 `taskcli` into a real workspace member). See the PRACTICE MAP in [`roadmap.md`](roadmap.md).

> **Gate 8** — all `practice/k8*` and `practice/c8*` judges green, the `p08` acceptance suite green, and the self-checks ticked, before Part D.

**Next:** [`09-executables.md`](09-executables.md) — packaging made it installable *in a venv*; now ship it as a standalone artifact (zipapp, shebang script, `uv tool install`) that runs with no venv at all.
