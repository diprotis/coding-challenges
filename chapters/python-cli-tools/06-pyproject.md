# Phase 6 — `pyproject.toml` & the `src` layout

> **In one line:** one declarative file (`pyproject.toml`) says *who* your package is and *how* to build it, and a `src/` layout makes sure you test the installed thing — not a lucky import. **Assumes:** phase 5 (`argparse` — you built `taskcli` with subcommands; now make it something a colleague can *install*, not just a `.py` you email around).

## The hook

You built `taskcli`. It works when *you* run `python3 taskcli.py add "ship it"`. So you send the file to a teammate — `ModuleNotFoundError`. They `cd` somewhere else and try again — a different error. What they actually want is to type `taskcli` like they type `git`, not `python3 /some/path/taskcli.py`. The gap between "a script that runs on my machine" and "a tool other people install" is **packaging**, and in modern Python it starts with exactly one file.

If you've read old Stack Overflow answers you've seen `setup.py`, maybe `setup.cfg`. You asked whether you still need `setup.py` "or something else." Short answer: **something else** — and this phase is it.

## 6.1 What `pyproject.toml` *is* (and the death of `setup.py`)

**Intuition.** `pyproject.toml` is a single, *declarative* file at the root of your project that answers two questions: **who is this package** (its name, version, description, what Python it needs — the *metadata*) and **how do you build it** (which *build backend* turns your `.py` files into an installable artifact). Declarative means you write *facts in a table*, not *code that runs*. It's `TOML` — the same "keys, values, and `[tables]`" format you've seen in tool configs — so a machine can read your project's identity without executing anything.

That last part is the whole reason it exists. The old way, `setup.py`, was a **Python script** you ran:

```python
# setup.py — the LEGACY, imperative way (you don't need this anymore)
from setuptools import setup

setup(
    name="taskcli",
    version="0.1.0",
    description="A tiny task manager",
    python_requires=">=3.12",
    entry_points={"console_scripts": ["taskcli = taskcli.cli:main"]},
)
```

To learn your package's *name*, a tool had to **execute** that file — and it could do anything: import numpy, hit the network, branch on the OS. Slow, unsandboxable, irreproducible. [PEP 518](https://peps.python.org/pep-0518/) (the `[build-system]` table) and [PEP 621](https://peps.python.org/pep-0621/) (the `[project]` metadata table) replaced it with a file you *read*, not *run*:

```toml
# pyproject.toml — the MODERN, declarative equivalent of all of the above
[project]
name = "taskcli"
version = "0.1.0"
description = "A tiny task manager"
requires-python = ">=3.12"

[project.scripts]
taskcli = "taskcli.cli:main"

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"
```

**Same facts, no executable.** You almost never write `setup.py` anymore; even projects that *use* setuptools as their backend now declare everything in `pyproject.toml`. When you see `setup.py` today it's usually a legacy repo or a rare build that needs to compile C extensions imperatively.

> **Quick check:** Why can a package index or a build tool read `name` and `version` from `pyproject.toml` *without running any of your code*, but couldn't with `setup.py`? <details><summary>Answer</summary>`pyproject.toml` is data (TOML) — you parse it. `setup.py` is a program — the only way to find out what `setup(...)` was called with was to *execute* the script, which is slow, non-reproducible, and a security risk. Declarative-over-imperative is the entire point of the migration.</details>

## 6.2 The three tables — walking the real `ccwc` line by line

This repo already has a real, minimal example you can open: [`challenges/01-wc/pyproject.toml`](../../challenges/01-wc/pyproject.toml). It's the `ccwc` tool (your Build-Your-Own-`wc` challenge). Here it is in full — sixteen lines, three conceptual tables:

```toml
[project]                                          # ── table 1: WHO ──
name = "ccwc"
version = "0.1.0"
description = "Coding Challenges wc — build your own wc tool"
requires-python = ">=3.12"
dependencies = []

[project.scripts]                                  # ── the command ──
ccwc = "ccwc.cli:main"

[build-system]                                     # ── table 2: HOW ──
requires = ["hatchling"]
build-backend = "hatchling.build"

[tool.hatch.build.targets.wheel]                   # ── backend-specific ──
packages = ["src/ccwc"]
```

![The three conceptual tables of the real ccwc pyproject.toml: [project] is WHO the package is, [project.scripts] the command it installs, [build-system]+[tool.hatch] HOW to build the wheel — one declarative file, no setup.py.](assets/figures/fig-6-anatomy.png)

**`[project]` — the PEP 621 metadata (WHO).** Each field describes the package's identity:

- `name = "ccwc"` — the *distribution name* (what you'd `pip install`, what shows on PyPI).
- `version = "0.1.0"` — the release version.
- `description = "..."` — the one-line summary.
- `requires-python = ">=3.12"` — refuses to install on older interpreters.
- `dependencies = []` — runtime third-party packages; empty because `ccwc` is stdlib-only.

Optional `[project]` fields you'll meet later: `readme`, `license`, `authors`, `classifiers`, `optional-dependencies` (extras). The five above are load-bearing.

**`[build-system]` — the build backend (HOW).** This table (PEP 518) tells an installer what to *fetch* and *call* to build your package: `requires = ["hatchling"]` is the build-time dependency, `build-backend = "hatchling.build"` the import path the installer invokes. **Not the same as runtime `dependencies`** — `hatchling` builds the wheel and is then gone; it's never installed alongside `ccwc`.

**`[project.scripts]` — the entry point (the command).** `ccwc = "ccwc.cli:main"` says: install a command `ccwc` that calls `main` in module `ccwc.cli`. And indeed [`challenges/01-wc/src/ccwc/cli.py`](../../challenges/01-wc/src/ccwc/cli.py) defines `def main() -> None:`. Phase 7 dissects how `pkg.module:func` resolves at runtime.

**`[tool.hatch.build.targets.wheel]`** is a *backend-specific* table — the `[tool.<name>]` namespace is where any tool stashes its own config. `packages = ["src/ccwc"]` tells hatchling "the code lives at `src/ccwc`," which it needs because of the `src` layout (§6.4).

> **Quick check:** `hatchling` appears in `[build-system].requires` but not in `[project].dependencies`. If `ccwc` needed `requests` at runtime, which table would it go in — and would `hatchling` get installed onto the end user's machine? <details><summary>Answer</summary>`requests` goes in `[project].dependencies` (runtime). `hatchling` stays in `[build-system].requires` (build-time only) and is **not** installed alongside `ccwc` — it does its job during the build and disappears. Two different lifecycles, two different tables.</details>

## 6.3 Build backends — same wheel, your choice of factory

**Intuition.** The build backend is the *factory* that takes your source + your `pyproject.toml` and stamps out a **wheel** — a `.whl` file, which is just a zip of your package plus its metadata, the standard installable format. Crucially, the wheel format is a *standard*: whichever backend you pick, the wheel a user installs is interchangeable. The backend is an implementation detail of *building*, not of *using*.

| Backend | `build-backend` | Notes |
|---------|-----------------|-------|
| **hatchling** | `hatchling.build` | Modern, near-zero-config, great `src`-layout defaults. **What this repo uses.** |
| setuptools | `setuptools.build_meta` | The venerable default; needed for C extensions. |
| flit-core | `flit_core.buildapi` | Minimalist, pure-Python packages. |
| pdm-backend | `pdm.backend` | Ships with the PDM tool. |
| uv_build | `uv_build` | `uv`'s own fast backend (newer). |

**Worked example — what the factory emits.** Feed `ccwc`'s source + metadata to hatchling and out comes `ccwc-0.1.0-py3-none-any.whl`. Decode the name: `ccwc` (name) · `0.1.0` (version) · `py3` (any Python 3) · `none` (no ABI — application binary interface; a pure-Python wheel isn't tied to one interpreter's compiled-extension format) · `any` (any OS). Install it and you get both `import ccwc` **and** the `ccwc` command on your PATH.

![Build flow: pyproject.toml (how) + src/ccwc/ (what) feed the hatchling backend, which builds a wheel; pip/uv install it, and then both `import ccwc` and the `ccwc` command work.](assets/figures/fig-6-build-flow.png)

This repo uses hatchling because it's modern and near-zero-config: the single `[tool.hatch...] packages = ["src/ccwc"]` line is the *only* backend-specific setup, there purely to point at the `src` layout.

## 6.4 The `src/` layout — and why "you must install it to import it" is a *feature*

**Intuition.** There are two ways to arrange a package. The **flat layout** puts the package folder right in the repo root (`taskcli/__init__.py` next to `pyproject.toml`). The **src layout** tucks it one level down: `src/taskcli/__init__.py`. That one extra directory changes something profound: with the flat layout, `import taskcli` works *just because you're standing in the repo root* — the current directory is on `sys.path`. With the src layout, `src/taskcli` is **not** on `sys.path`, so `import taskcli` fails **until you actually install the package**.

That sounds like a bug. It's the feature. Here's the real ccwc tree:

![The real challenges/01-wc tree: pyproject.toml, src/ccwc/{__init__.py, cli.py}, and tests/ beside src/. Code lives under src/ — you must INSTALL the package before `import ccwc` works.](assets/figures/fig-6-src-layout.png)

**Why it's a feature.** When your tests do `import ccwc`, which `ccwc` do they get?

- *Flat layout:* maybe the loose source folder in the repo root — code that was **never built or installed**, possibly missing a data file the real wheel includes. Your tests pass; your users' install is broken; you never find out.
- *Src layout:* `src/ccwc` isn't importable by accident. To run the tests you must first install the package (usually *editable*: `pip install -e .` / `uv sync`), so they import the **installed** `ccwc` — the exact artifact a user gets. Broken packaging fails the tests *first*, on your machine.

Notice `tests/` lives *beside* `src/`, not inside it, and has no `__init__.py`: tests aren't part of the shipped package, and keeping them un-packaged forces the installed-import path.

> **Quick check:** You clone this repo, `cd challenges/01-wc`, open `python3`, and type `import ccwc`. Before running anything else, will it succeed? <details><summary>Answer</summary>Not reliably — `ccwc` lives under `src/`, which is not on `sys.path`, so a bare `import ccwc` from the `01-wc` directory fails **unless the package has been installed** (e.g. `uv sync` at the repo root installs the workspace member editable). That enforced install step is exactly what guarantees your tests run against the real, built package rather than the loose source. (This is why kata `k6b-srclayout` exists — it lints for this layout.)</details>

## 6.5 `name` vs import name (and single-sourcing the version)

One last trap. There are **two** names in play and they are not the same thing:

- The **distribution name** — `[project].name`, `"ccwc"` — is what you `pip install` and what appears on an index. It may contain hyphens (`my-cool-tool`).
- The **import name** — what you type after `import` — is the package *directory* name (`src/ccwc/` → `import ccwc`). It must be a valid Python identifier (no hyphens).

For `ccwc` they match. But `pip install pillow` gives you `import PIL`; `pip install beautifulsoup4` gives you `import bs4`. Nothing forces the two equal — but when they match (the sane default) life is simpler, which is why `ccwc`'s distribution name and its `src/ccwc` folder agree.

**Version single-sourcing (brief).** Writing `version = "0.1.0"` in `pyproject.toml` *and* `__version__ = "0.1.0"` in `__init__.py` is two places to forget. Backends support `dynamic = ["version"]` to *read* the version from the code (or a VCS tag) at build time — one source of truth. `ccwc` keeps a literal `version`; just know `dynamic` exists.

> **Quick check:** A colleague runs `pip install scikit-learn` then `import scikit-learn` and gets a `SyntaxError`. What did they get wrong? <details><summary>Answer</summary>The distribution name (`scikit-learn`, hyphenated) is not the import name. The import name is `sklearn` — `import sklearn`. Hyphens are legal in distribution names but illegal in Python identifiers, so the two *cannot* be equal here. Always check a package's docs for its import name.</details>

## Exercises

**E6.1 — Annotate the real `ccwc` pyproject (reader-solved).** Open [`challenges/01-wc/pyproject.toml`](../../challenges/01-wc/pyproject.toml). For each of the nine non-blank, non-header (`key = value`) lines, write one sentence: what does this line *declare*, and which of the tables does it belong to? <details><summary>Answer</summary>

1. `name = "ccwc"` — **[project]** — the distribution name (what you'd install / see on an index) and, here, also the import name.
2. `version = "0.1.0"` — **[project]** — the release version, MAJOR.MINOR.PATCH.
3. `description = "Coding Challenges wc — build your own wc tool"` — **[project]** — the one-line human summary.
4. `requires-python = ">=3.12"` — **[project]** — the interpreter constraint; install is refused on < 3.12.
5. `dependencies = []` — **[project]** — runtime third-party deps; empty because `ccwc` is stdlib-only.
6. `ccwc = "ccwc.cli:main"` — **[project.scripts]** — install a console command `ccwc` that calls `main()` in module `ccwc.cli` (Phase 7 shows the resolution).
7. `requires = ["hatchling"]` — **[build-system]** — the build-time dependency to fetch before building.
8. `build-backend = "hatchling.build"` — **[build-system]** — the import path of the backend the installer calls to build the wheel.
9. `packages = ["src/ccwc"]` — **[tool.hatch.build.targets.wheel]** — backend-specific: tells hatchling the code is under the `src` layout at `src/ccwc`.

(Bonus: `[tool.hatch...]` is *backend-specific* config living in the shared `[tool.<name>]` namespace — a different backend wouldn't read it.)</details>

**E6.2 — Prove the src layout is doing its job (hands-on).** In a terminal at the repo root:
```bash
uv sync                                    # installs the workspace member(s) editable
uv run python -c "import ccwc; print(ccwc.__file__)"   # succeeds — prints a path under src/ccwc/
cd challenges/01-wc && python3 -c "import ccwc"          # try a *bare* interpreter here
```
Notice the first `import` works (the package is installed) and observe what the last line does with a plain `python3` that hasn't got the install on its path. Then open `src/ccwc/cli.py` and confirm the `main` that `[project.scripts]` points at actually exists. (Don't implement it — that's your challenge-01 work. You're just verifying the *wiring*.)

**Practice:** now do [`practice/k6a-writepyproject`](practice/k6a-writepyproject/) (E — generate a valid `pyproject.toml` and round-trip it through `tomllib`) and [`practice/k6b-srclayout`](practice/k6b-srclayout/) (M — lint a project for correct `src` layout), then the challenge [`practice/c6-pyprojectlint`](practice/c6-pyprojectlint/) (H — a pre-publish CI gate that rejects a broken `pyproject.toml`). See the PRACTICE MAP in the [roadmap](roadmap.md).

> **Gate 6** — all `practice/k6*` and `practice/c6*` judges green + self-checks ticked before Phase 7. You should be able to write a minimal `pyproject.toml` (three tables) from memory, explain why `src/` code isn't importable until installed, and name the difference between distribution name and import name.

**Next:** [`07-entry-points.md`](07-entry-points.md) — that `ccwc = "ccwc.cli:main"` line is a promise; Phase 7 shows exactly how the console command resolves to your function at runtime, and how `python -m` reaches the same code by a different door.
